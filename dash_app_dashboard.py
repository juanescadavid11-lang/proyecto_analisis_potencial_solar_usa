# dash_app_dashboard.py
import dash
from dash import dcc, html, dash_table
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px

#  Inicializar app con tema oscuro 
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.CYBORG])
server = app.server

#  Cargar datos 
df_kw = pd.read_csv("potencial_kw_por_estado.csv")
df_co2 = pd.read_csv("reduccion_co2_top10.csv")
df_instalaciones = pd.read_csv("instalaciones_y_potencial.csv")
df_prioridad = pd.read_csv("estados_prioritarios_inversion.csv")
df_top50 = pd.read_csv("top50_regiones_potencial.csv")
df_top3 = pd.read_csv("top3_estados_instalaciones.csv")
df_low_covered_high_kw = pd.read_csv("bajo_cobertura_alto_potencial.csv")

#  KPIs 
total_kw = df_kw["total_kw"].sum()
total_co2 = df_co2["total_co2"].sum()
total_instalaciones = df_instalaciones["instalaciones"].sum()

#  Función para aplicar tema oscuro 
def set_dark(fig):
    fig.update_layout(template="plotly_dark", font=dict(size=10), margin=dict(l=20, r=20, t=40, b=20))
    return fig

#  Gráficas 
fig_kw = set_dark(px.bar(
    df_kw.sort_values("total_kw", ascending=False),
    x="state_name", y="total_kw",
    labels={"state_name": "Estado", "total_kw": "kW Total"},
    color="total_kw", color_continuous_scale="YlOrBr"
))

fig_co2 = set_dark(px.bar(
    df_co2, x="state_name", y="total_co2",
    labels={"state_name": "Estado", "total_co2": "Ton CO₂"},
    color="total_co2", color_continuous_scale="Greens"
))

fig_instalaciones = set_dark(px.bar(
    df_instalaciones, x="state_name", y=["instalaciones", "potencial_paneles"],
    barmode="group",
    labels={"value": "Cantidad", "state_name": "Estado", "variable": "Categoría"}
))

fig_prioridad = set_dark(px.bar(
    df_prioridad, x="state_name",
    y=["potencial_kw", "instalaciones_existentes", "total_co2"],
    barmode="group",
    labels={"value": "Valor", "state_name": "Estado", "variable": "Indicador"},
    title="Estados con alto potencial solar, baja instalación y gran impacto ambiental"
))

fig_top3 = set_dark(px.pie(
    df_top3, names='state_name', values='total_instalaciones',
    hole=0.4, title='Top 3 Estados principales para instalación de paneles solares'
))

fig_low_covered = set_dark(px.scatter(
    df_low_covered_high_kw,
    x='avg_covered',
    y='total_kw',
    color='state_name',
    size='total_kw',
    title=' Estados con bajo % de área cubierta pero alto potencial solar',
    labels={'avg_covered': '% Área cubierta', 'total_kw': 'Potencial solar total (kW)'}
))


#  Layout 
app.layout = dbc.Container([
    # Título
    dbc.Row([
        dbc.Col(
            html.H3("🌞 Dashboard de Potencial Solar en EE.UU.",
                    style={"color": "orange", "textAlign": "center"})
        )
    ]),

    # KPIs
    dbc.Row([
        dbc.Col(dbc.Card([
            dbc.CardBody([
                html.H5("⚡ Potencial Solar Total", className="text-light"),
                html.H3(f"{total_kw:,.0f} kW", className="text-warning")
            ])
        ], className="shadow-sm bg-dark"), width=4),

        dbc.Col(dbc.Card([
            dbc.CardBody([
                html.H5("🌱 CO₂ Reducido", className="text-light"),
                html.H3(f"{total_co2:,.0f} Ton", className="text-success")
            ])
        ], className="shadow-sm bg-dark"), width=4),

        dbc.Col(dbc.Card([
            dbc.CardBody([
                html.H5("🔋 Instalaciones", className="text-light"),
                html.H3(f"{total_instalaciones:,}", className="text-info")
            ])
        ], className="shadow-sm bg-dark"), width=4),
    ], className="mb-2"),

    # Gráficas fila 2
    dbc.Row([
        dbc.Col(dbc.Card([
            dbc.CardHeader("⚡ Potencial solar por estado", className="bg-secondary text-light p-2"),
            dbc.CardBody(dcc.Graph(figure=fig_kw, style={"height": "300px"}))
        ], className="shadow-sm bg-dark"), width=6),

        dbc.Col(dbc.Card([
            dbc.CardHeader("🌱 Reducción de CO₂ (Top 10)", className="bg-secondary text-light p-2"),
            dbc.CardBody(dcc.Graph(figure=fig_co2, style={"height": "300px"}))
        ], className="shadow-sm bg-dark"), width=6),
    ], className="mb-2"),

    # Gráficas fila 3
    dbc.Row([
        dbc.Col(dbc.Card([
            dbc.CardHeader("🔋 Instalaciones vs Potencial", className="bg-secondary text-light p-2"),
            dbc.CardBody(dcc.Graph(figure=fig_instalaciones, style={"height": "300px"}))
        ], className="shadow-sm bg-dark"), width=6),

        dbc.Col(dbc.Card([
            dbc.CardHeader("🏆 Estados prioritarios", className="bg-secondary text-light p-2"),
            dbc.CardBody(dcc.Graph(figure=fig_prioridad, style={"height": "300px"}))
        ], className="shadow-sm bg-dark"), width=6),
    ], className="mb-2"),

    # Fila 4: Pie + Tabla
    dbc.Row([
        dbc.Col(dbc.Card([
            dbc.CardHeader("🥇 Top 3 Estados principales", className="bg-secondary text-light p-2"),
            dbc.CardBody(dcc.Graph(figure=fig_top3, style={"height": "250px"}))
        ], className="shadow-sm bg-dark"), width=6),

        dbc.Col(dbc.Card([
            dbc.CardHeader("📍 Top 50 regiones (scroll)", className="bg-secondary text-light p-2"),
            dbc.CardBody(
                dash_table.DataTable(
                    data=df_top50.to_dict("records"),
                    columns=[{"name": i, "id": i} for i in df_top50.columns],
                    page_size=5,
                    style_table={'overflowX': 'auto', 'height': '200px', 'overflowY': 'scroll'},
                    style_header={'backgroundColor': '#111111', 'color': 'white', 'fontWeight': 'bold'},
                    style_cell={'backgroundColor': '#1e1e1e', 'color': 'white', 'fontSize': 10}
                )
            )
        ], className="shadow-sm bg-dark"), width=6),
    ], className="mb-2"),

    # Fila 5: Gráfico de baja cobertura y alto potencial
    dbc.Row([
        dbc.Col(dbc.Card([
            dbc.CardHeader(" Estados con baja cobertura y alto potencial solar", className="bg-secondary text-light p-2"),
            dbc.CardBody(dcc.Graph(figure=fig_low_covered, style={"height": "350px"}))
        ], className="shadow-sm bg-dark"), width=12),
    ], className="mb-2"),


    # Fila 6: Mapa
    dbc.Row([
        dbc.Col(dbc.Card([
            dbc.CardHeader("🗺 Mapa Geoespacial del Potencial Solar", className="bg-secondary text-light p-2"),
            dbc.CardBody(html.Iframe(srcDoc=open("mapa_potencial_solar.html", "r", encoding="utf-8").read(),
                                     style={"height": "400px", "width": "100%", "border": "none"}))
        ], className="shadow-sm bg-dark"), width=12),
    ], className="mb-2")
], fluid=True)

#  Ejecutar 
if __name__ == "__main__":
    app.run(debug=True)


#python3 dash_app_dashboard.py
