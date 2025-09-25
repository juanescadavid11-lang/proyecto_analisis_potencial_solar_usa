import pandas as pd
import mysql.connector
import numpy as np

# Leer CSV
csv_path = '/Users/juanestebancadavidcano/Downloads/solar.csv'
df = pd.read_csv(csv_path)

# Reemplazar 'nan' (string) y np.nan por None
df = df.replace('nan', None)
df = df.replace(np.nan, None)

# Truncar la columna para evitar errores de longitud
df['install_size_kw_buckets'] = df['install_size_kw_buckets'].apply(
    lambda x: str(x)[:400] if x is not None else None
)

# Conectar a MySQL
conn = mysql.connector.connect(
    host='127.0.0.1',
    user='root',
    password='Juananalisisdedatos11*',
    database='energia_solar'
)
cursor = conn.cursor()

# Preparar consulta SQL
columns = df.columns.tolist()
placeholders = ', '.join(['%s'] * len(columns))
columns_str = ', '.join([f"`{col}`" for col in columns])

insert_sql = f"INSERT IGNORE INTO solar_potential ({columns_str}) VALUES ({placeholders})"

# Insertar datos fila por fila
inserted_rows = 0
for _, row in df.iterrows():
    values = tuple(row)
    cursor.execute(insert_sql, values)
    inserted_rows += 1

# Guardar cambios y cerrar conexión
conn.commit()
cursor.close()
conn.close()

print(f"✅ {inserted_rows} filas insertadas en la tabla 'solar_potential'.")
