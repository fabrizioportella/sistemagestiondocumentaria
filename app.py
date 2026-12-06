from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import streamlit as st
import pandas as pd
import plotly.express as px

from database.db import init_db, seed_demo, get_connection
from src.ui import apply_styles

st.set_page_config(
    page_title="SIGDTM | Municipalidad Provincial de Yau",
    page_icon="🏛",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_styles()

init_db()
seed_demo()

st.sidebar.markdown("## 🏛 SIGDTM")
st.sidebar.caption("Municipalidad Provincial de Yau")

st.title("SIGDTM")
st.caption("Sistema Inteligente de Gestión Documental y Trámites Municipales")

conn = get_connection()
total = conn.execute("SELECT COUNT(*) FROM tramites").fetchone()[0]
pendientes = conn.execute("SELECT COUNT(*) FROM tramites WHERE estado='Pendiente'").fetchone()[0]
proceso = conn.execute("SELECT COUNT(*) FROM tramites WHERE estado='En proceso'").fetchone()[0]
finalizados = conn.execute("SELECT COUNT(*) FROM tramites WHERE estado='Finalizado'").fetchone()[0]
prioritarios = conn.execute("SELECT COUNT(*) FROM tramites WHERE prioridad_pred='Prioridad alta'").fetchone()[0]
promedio = conn.execute(
    """SELECT AVG(CASE WHEN estado='Finalizado'
       THEN julianday('now') - julianday(fecha_registro) END) FROM tramites"""
).fetchone()[0]
rows = conn.execute(
    "SELECT tipo_tramite, estado, categoria_ml, prioridad_pred FROM tramites"
).fetchall()
df = pd.DataFrame([dict(row) for row in rows])
conn.close()

cards = [
    ("Total trámites", total),
    ("Pendientes", pendientes),
    ("En proceso", proceso),
    ("Finalizados", finalizados),
    ("Prioritarios", prioritarios),
    ("Tiempo promedio", f"{promedio:.1f} días" if promedio else "Sin datos"),
]
for offset in range(0, len(cards), 3):
    columns = st.columns(3)
    for column, (label, value) in zip(columns, cards[offset:offset + 3]):
        with column:
            st.markdown(
                f'<div class="metric-card"><small>{label}</small><h3>{value}</h3></div>',
                unsafe_allow_html=True,
            )

st.divider()
left, right = st.columns(2)
with left:
    st.subheader("Trámites por categoría")
    if not df.empty:
        categories = df["categoria_ml"].fillna("Sin clasificar").value_counts().reset_index()
        categories.columns = ["Categoría", "Cantidad"]
        fig = px.bar(categories, x="Cantidad", y="Categoría", orientation="h", color="Cantidad",
                     color_continuous_scale=["#90caf9", "#1565c0"])
        fig.update_layout(
            height=360,
            paper_bgcolor="#f4f7fb",
            plot_bgcolor="#ffffff",
            font=dict(color="#172b4d"),
            xaxis=dict(color="#172b4d", gridcolor="#dce3ec"),
            yaxis=dict(color="#172b4d", gridcolor="#dce3ec"),
            coloraxis_colorbar=dict(
                tickfont=dict(color="#172b4d"),
                title_font=dict(color="#172b4d"),
            ),
        )
        fig.update_yaxes(tickangle=0, automargin=True, tickfont=dict(size=12))
        fig.update_xaxes(tickangle=0, automargin=True, tickfont=dict(size=12))
        st.plotly_chart(fig, use_container_width=True, theme=None)
with right:
    st.subheader("Estado de trámites")
    if not df.empty:
        states = df["estado"].value_counts().reset_index()
        states.columns = ["Estado", "Cantidad"]
        fig = px.pie(states, values="Cantidad", names="Estado", hole=.55,
                     color_discrete_sequence=["#1976d2", "#42a5f5", "#90caf9", "#ffb74d"])
        fig.update_layout(
            height=360,
            paper_bgcolor="#f4f7fb",
            plot_bgcolor="#ffffff",
            font=dict(color="#172b4d"),
            legend=dict(font=dict(color="#172b4d")),
        )
        st.plotly_chart(fig, use_container_width=True, theme=None)
