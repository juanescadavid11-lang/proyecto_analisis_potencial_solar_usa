import pandas as pd
import mysql.connector 
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px

# 🔗 Conexión a MySQL
conn = mysql.connector.connect(
    host='127.0.0.1',
    user='root',
    password='Juananalisisdedatos11*',
    database='energia_solar'
)

# Cargar todos los datos de la base para análisis adicionales con pandas
df = pd.read_sql("SELECT * FROM solar_potential", conn)
print("✅ Datos cargados desde MySQL. Dimensiones:", df.shape)

# --- Limpiar datos percent_covered ---
df_limpio = df[(df['percent_covered'] >= 0) & (df['percent_covered'] <= 100)]
print(f"✅ Datos limpiados: {df_limpio.shape[0]} filas dentro del rango válido (0-100) para percent_covered")

# 1️⃣ Consulta: Top estados por kw_total
query_kw = """
SELECT state_name, SUM(kw_total) AS total_kw
FROM solar_potential
GROUP BY state_name
ORDER BY total_kw DESC;
"""
df_kw = pd.read_sql(query_kw, conn)
print("🔹 Potencial solar por estado (kw_total):")
print(df_kw)

# 2️⃣ Consulta: Top 10 estados por reducción de CO2
query_co2 = """
SELECT state_name, SUM(carbon_offset_metric_tons) AS total_co2
FROM solar_potential
GROUP BY state_name
ORDER BY total_co2 DESC
LIMIT 10;
"""
df_co2 = pd.read_sql(query_co2, conn)
print("\n🔹 Reducción de CO2 por estado (Top 10):")
print(df_co2)

#grafica de query_co2
fig = px.bar(
    df_co2,
    x='state_name',
    y='total_co2',
    color='total_co2',
    color_continuous_scale='Greens',
    title='Top 10 Estados con mayor reducción de CO₂',
    labels={'state_name': 'Estado', 'total_co2': 'Toneladas de CO₂ evitadas'}
)
fig.update_layout(
    xaxis_tickangle=-45,
    yaxis_title="Toneladas de CO₂ evitadas",
    xaxis_title="Estado"
)
fig.show()

# 3️⃣ Consulta: Relación entre paneles instalados y potencial desaprovechado:
query_instalaciones = ("""
SELECT state_name,
       SUM(existing_installs_count) AS instalaciones,
       SUM(number_of_panels_total) AS potencial_paneles
FROM solar_potential
GROUP BY state_name
ORDER BY potencial_paneles DESC
LIMIT 10;
""")
df_instalaciones = pd.read_sql(query_instalaciones, conn)
print("\n🔹 Total instalaciones y potencial de paneles por estado (Top 10):")
print(df_instalaciones)

#grafica de query_instalaciones
fig = px.bar(
    df_instalaciones,
    x='state_name',
    y=['instalaciones', 'potencial_paneles'],
    barmode='group',
    title='🔋 Instalaciones existentes y potencial de paneles por estado (Top 10)',
    labels={'value': 'Cantidad', 'state_name': 'Estado', 'variable': 'Categoría'}
)
fig.show()

# 4️⃣ Consulta para obtener datos geoespaciales
query_mapa = """
SELECT region_name, lat_avg, lng_avg, kw_total
FROM solar_potential
WHERE lat_avg IS NOT NULL AND lng_avg IS NOT NULL;
"""
df_mapa = pd.read_sql(query_mapa, conn)
print(df_mapa.head())
print(f"Total filas georreferenciadas: {len(df_mapa)}")

# ✅ Crear el mapa con folium
import folium

m = folium.Map(location=[39.5, -98.35], zoom_start=4)
for _, row in df_mapa.iterrows():
    popup_text = f"Región: {row['region_name']}<br>Potencial: {row['kw_total']:.0f} kW"
    folium.CircleMarker(
        location=[row['lat_avg'], row['lng_avg']],
        radius=5,
        popup=popup_text,
        color='orange',
        fill=True,
        fill_opacity=0.7
    ).add_to(m)
m.save("mapa_potencial_solar.html")
print("✅ Mapa generado correctamente. Abre 'mapa_potencial_solar.html' para verlo.")

# 5️⃣ CONSULTA: Identificar 3 estados prioritarios para inversión
query_prioridad = """
SELECT state_name,
       SUM(kw_total) AS potencial_kw,
       SUM(existing_installs_count) AS instalaciones_existentes,
       SUM(carbon_offset_metric_tons) AS total_co2
FROM solar_potential
GROUP BY state_name
ORDER BY potencial_kw DESC
LIMIT 10;
"""
df_prioridad = pd.read_sql(query_prioridad, conn)
print("\n🔍 Estados con mayor potencial solar, pocas instalaciones y alto impacto ambiental:")
print(df_prioridad)

# Graficar para comparar los tres factores
fig = px.bar(
    df_prioridad,
    x='state_name',
    y=['potencial_kw', 'instalaciones_existentes', 'total_co2'],
    barmode='group',
    title='Estados prioritarios para inversión en energía solar',
    labels={'value': 'Valor', 'variable': 'Indicador', 'state_name': 'Estado'}
)
fig.show()

# 6️⃣ CONSULTA: Regiones específicas (census tracts) con mayor impacto
query_top50_regiones = """
SELECT region_name, state_name, yearly_sunlight_kwh_total, carbon_offset_metric_tons, number_of_panels_total
FROM solar_potential
ORDER BY carbon_offset_metric_tons DESC
LIMIT 50;
"""
df_top50 = pd.read_sql(query_top50_regiones, conn)
print("\n📍 Top 50 regiones con mayor potencial ambiental y solar:")
print(df_top50.head(10))

# 7️⃣ Consulta top 3 estados por instalaciones
query_top3_instalaciones = """
SELECT state_name, SUM(existing_installs_count) AS total_instalaciones
FROM solar_potential
GROUP BY state_name
ORDER BY total_instalaciones DESC
LIMIT 3;
"""
df_top3 = pd.read_sql(query_top3_instalaciones, conn)
print(df_top3)

#grafica de top3 instalaciones
fig = px.pie(
    df_top3,
    names='state_name',
    values='total_instalaciones',
    title='Top 3 Estados principales para instalación de paneles solares',
    hole=0.4
)
fig.show()

# 8️⃣ Consulta : Estados con bajo % de área cubierta pero alto potencial solar (con limpieza)
df_low_covered_high_kw = (
    df_limpio
    .groupby('state_name')
    .agg(avg_covered=('percent_covered', 'mean'), total_kw=('kw_total', 'sum'))
    .sort_values(by='avg_covered', ascending=True)
    .reset_index()
)

print("\n🔍 Estados con baja cobertura pero alto potencial solar (datos limpios):")
print(df_low_covered_high_kw.head(10))

# Gráfica 1
fig1 = px.scatter(
    df_low_covered_high_kw,
    x='avg_covered',
    y='total_kw',
    color='state_name',
    size='total_kw',
    title='Estados con bajo % de área cubierta pero alto potencial solar',
    labels={'avg_covered': '% Área cubierta', 'total_kw': 'Potencial solar total (kW)'}
)
fig1.show()

# 🔚 Cerrar conexión al final
conn.close()

# Guardar resultados en archivos CSV para usar en Power BI o Streamlit
ruta_descargas = "/Users/juanestebancadavidcano/Downloads"

df_kw.to_csv(f"{ruta_descargas}/potencial_kw_por_estado.csv", index=False)
df_co2.to_csv(f"{ruta_descargas}/reduccion_co2_top10.csv", index=False)
df_instalaciones.to_csv(f"{ruta_descargas}/instalaciones_y_potencial.csv", index=False)
df_top50.to_csv(f"{ruta_descargas}/top50_regiones_potencial.csv", index=False)
df_prioridad.to_csv(f"{ruta_descargas}/estados_prioritarios_inversion.csv", index=False)
df_mapa.to_csv(f"{ruta_descargas}/datos_geoespaciales.csv", index=False)
df_top3.to_csv(f"{ruta_descargas}/top3_estados_instalaciones.csv", index=False)
df_low_covered_high_kw.to_csv("bajo_cobertura_alto_potencial.csv", index=False)
