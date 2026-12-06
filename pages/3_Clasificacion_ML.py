import sys
from pathlib import Path
import streamlit as st
import plotly.figure_factory as ff

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.classification import classify_text, load_classifier, train_classifier

st.set_page_config(page_title="Clasificación ML", page_icon="🤖", layout="wide")
from src.ui import apply_styles

apply_styles()
st.title("Clasificación automática mediante Machine Learning")

texto = st.text_area("Descripción de la solicitud", height=140,
                     placeholder="Ejemplo: Solicito licencia de funcionamiento para un comercio")
col1, col2 = st.columns([1, 4])
with col1:
    clasificar = st.button("Clasificar solicitud", use_container_width=True)
with col2:
    reentrenar = st.button("Reentrenar modelo", use_container_width=True)

if reentrenar:
    _, metricas = train_classifier()
    st.success("Modelo reentrenado con datos sintéticos.")
else:
    _, metricas = load_classifier()

if clasificar and texto.strip():
    categoria, confianza, _ = classify_text(texto)
    st.subheader("Resultado")
    st.metric("Categoría predicha", categoria)
    st.metric("Confianza", f"{confianza:.1%}")
    correccion = st.selectbox("Corrección del trabajador", [
        "Licencias de funcionamiento",
        "Catastro y certificados de posesión",
        "Administración tributaria",
        "Atención ciudadana",
        "Recursos humanos",
        "Otros trámites",
    ])
    st.caption("La corrección queda disponible para revisión y futuras mejoras del dataset.")

st.divider()
st.subheader("Evaluación reproducible")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Accuracy", f"{metricas['accuracy']:.1%}")
c2.metric("Precision", f"{metricas['precision']:.1%}")
c3.metric("Recall", f"{metricas['recall']:.1%}")
c4.metric("F1-score", f"{metricas['f1']:.1%}")

labels = metricas["labels"]
matrix = metricas["confusion_matrix"]
short_labels = [
    "Licencias" if "Licencias" in label else
    "Catastro" if "Catastro" in label else
    "Tributaria" if "tributaria" in label else
    "Atención" if "Atención" in label else
    "RR. HH." if "humanos" in label else
    "Otros"
    for label in labels
]
fig = ff.create_annotated_heatmap(
    matrix, x=short_labels, y=short_labels, colorscale="Blues", showscale=True
)
fig.update_layout(title="Matriz de confusión", xaxis_title="Predicción",
                  yaxis_title="Valor real", height=520,
                  paper_bgcolor="#f4f7fb", plot_bgcolor="#ffffff",
                  font=dict(color="#172b4d"),
                  xaxis=dict(color="#172b4d", tickangle=0, automargin=True,
                             tickfont=dict(size=12)),
                  yaxis=dict(color="#172b4d", automargin=True,
                             tickfont=dict(size=12)))
st.plotly_chart(fig, use_container_width=True, theme=None)
st.caption(
    f"Datos separados: {metricas['train_size']} ejemplos de entrenamiento y "
    f"{metricas['test_size']} de prueba. Los datos son sintéticos."
)
