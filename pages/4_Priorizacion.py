import sys
from pathlib import Path
from datetime import date
import streamlit as st
import plotly.graph_objects as go

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.prioritization import predict_priority, load_prioritizer, train_prioritizer

st.set_page_config(page_title="Priorización predictiva", page_icon="⚖️", layout="wide")
from src.ui import apply_styles

apply_styles()
st.title("Priorización predictiva")

col1, col2, col3 = st.columns(3)
with col1:
    antiguedad = st.number_input("Antigüedad del trámite (días)", 0, 365, 10)
    tipo = st.selectbox("Tipo de solicitud", [
        "Licencia de funcionamiento", "Certificado catastral", "Pago de impuesto",
        "Atención ciudadana", "Convocatoria de personal", "Mesa de partes",
    ])
with col2:
    tiempo_restante = st.number_input("Tiempo restante hasta vencimiento (días)", -365, 365, 15)
    urgencia = st.selectbox("Urgencia registrada", ["Alta", "Media", "Baja"])
with col3:
    retraso_area = st.slider("Historial de retrasos del área (días)", 0, 90, 5)
    reentrenar = st.button("Reentrenar modelo")

if reentrenar:
    _, metricas = train_prioritizer()
    st.success("Modelo de priorización reentrenado.")
else:
    _, metricas = load_prioritizer()

if st.button("Calcular prioridad", type="primary"):
    pred, probs, _ = predict_priority(
        antiguedad, tipo, tiempo_restante, urgencia, retraso_area
    )
    st.subheader("Resultado")
    st.success(f"Prioridad recomendada: {pred}")
    st.caption("Esta recomendación no reemplaza la decisión del trabajador municipal.")
    labels = list(probs.keys())
    values = [probs[label] for label in labels]
    fig = go.Figure(go.Bar(
        x=labels, y=values,
        text=[f"{value:.1%}" for value in values],
        textposition="auto",
        marker_color=["#90caf9", "#1976d2", "#ef5350"][:len(labels)],
    ))
    fig.update_layout(yaxis_tickformat=".0%", yaxis_range=[0, 1],
                      title="Probabilidad estimada por categoría", height=380,
                      paper_bgcolor="#f4f7fb", plot_bgcolor="#ffffff",
                      font=dict(color="#172b4d"),
                      xaxis=dict(color="#172b4d"),
                      yaxis=dict(color="#172b4d", gridcolor="#dce3ec"))
    st.plotly_chart(fig, use_container_width=True, theme=None)

st.divider()
c1, c2, c3, c4 = st.columns(4)
c1.metric("Accuracy", f"{metricas['accuracy']:.1%}")
c2.metric("Precision", f"{metricas['precision']:.1%}")
c3.metric("Recall", f"{metricas['recall']:.1%}")
c4.metric("F1-score", f"{metricas['f1']:.1%}")
