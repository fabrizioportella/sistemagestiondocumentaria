import sys
import re
from pathlib import Path
import streamlit as st
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from database.db import init_db, get_connection
from src.resume_analysis import extraer_texto_pdf, identificar_secciones, calcular_coincidencia

st.set_page_config(page_title="Gestión de currículos", page_icon="👥", layout="wide")
from src.ui import apply_styles

apply_styles()
init_db()
st.title("Gestión de currículos")

tab_convocatoria, tab_revision = st.tabs(["Convocatorias", "Revisión de candidatos"])

with tab_convocatoria:
    with st.form("nueva_convocatoria"):
        titulo = st.text_input("Título de la convocatoria")
        area = st.text_input("Área")
        descripcion = st.text_area("Descripción")
        requisitos = st.text_area("Requisitos separados por punto y coma")
        c1, c2 = st.columns(2)
        with c1:
            apertura = st.date_input("Fecha de apertura")
        with c2:
            cierre = st.date_input("Fecha de cierre")
        crear = st.form_submit_button("Crear convocatoria")
    if crear:
        if not all([titulo, area, descripcion, requisitos]):
            st.error("Complete todos los campos obligatorios.")
        elif cierre < apertura:
            st.error("La fecha de cierre no puede ser anterior a la apertura.")
        else:
            conn = get_connection()
            conn.execute(
                """INSERT INTO convocatorias
                (titulo, area, descripcion, requisitos, fecha_apertura, fecha_cierre)
                VALUES (?, ?, ?, ?, ?, ?)""",
                (titulo, area, descripcion, requisitos, apertura.isoformat(), cierre.isoformat()),
            )
            conn.commit()
            conn.close()
            st.success("Convocatoria registrada.")

with tab_revision:
    conn = get_connection()
    convocatorias = conn.execute(
        "SELECT id, titulo, requisitos FROM convocatorias WHERE activa=1 ORDER BY created_at DESC"
    ).fetchall()
    conn.close()
    if not convocatorias:
        st.info("No existen convocatorias activas.")
    else:
        opciones = {f"{row['id']} - {row['titulo']}": dict(row) for row in convocatorias}
        seleccion = st.selectbox("Convocatoria", list(opciones.keys()))
        convocatoria = opciones[seleccion]
        nombre = st.text_input("Nombre del postulante")
        cv = st.file_uploader("Currículo PDF", type=["pdf"])
        if st.button("Analizar currículo"):
            if not nombre or cv is None:
                st.error("Ingrese el nombre y adjunte un archivo PDF.")
            else:
                nombre_seguro = re.sub(r"[^A-Za-z0-9._-]", "_", cv.name)
                carpeta = ROOT / "uploads" / "curriculos" / str(convocatoria["id"])
                carpeta.mkdir(parents=True, exist_ok=True)
                ruta = carpeta / nombre_seguro
                ruta.write_bytes(cv.getbuffer())
                texto = extraer_texto_pdf(ruta)
                secciones = identificar_secciones(texto)
                puntaje, coincidencias = calcular_coincidencia(
                    texto, convocatoria["requisitos"]
                )
                conn = get_connection()
                conn.execute(
                    """INSERT INTO curriculos
                    (convocatoria_id, nombre_postulante, nombre_archivo, ruta_archivo,
                     texto_extraido, formacion, experiencia, competencias, puntaje,
                     coincidencias, observaciones)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        convocatoria["id"], nombre, nombre_seguro, str(ruta),
                        texto[:10000], ", ".join(secciones["formacion"]),
                        ", ".join(secciones["experiencia"]), ", ".join(secciones["competencias"]),
                        puntaje, ", ".join(coincidencias),
                        "Revisión humana requerida. No constituye descarte automático.",
                    ),
                )
                conn.commit()
                conn.close()
                st.metric("Puntuación objetivo de coincidencia", f"{puntaje:.1f}%")
                st.write("Coincidencias:", coincidencias or ["No se detectaron coincidencias"])
                st.caption("Puntuación basada solo en formación, experiencia y competencias requeridas.")

        conn = get_connection()
        curriculos = conn.execute(
            """SELECT nombre_postulante, puntaje, formacion, experiencia, competencias,
                      coincidencias, observaciones, created_at
               FROM curriculos WHERE convocatoria_id=? ORDER BY puntaje DESC""",
            (convocatoria["id"],),
        ).fetchall()
        conn.close()
        if curriculos:
            st.subheader("Resultados para el comité")
            st.dataframe(pd.DataFrame([dict(row) for row in curriculos]),
                         use_container_width=True, hide_index=True)
