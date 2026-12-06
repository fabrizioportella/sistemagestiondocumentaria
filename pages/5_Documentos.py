import sys
import re
from pathlib import Path
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from database.db import init_db, get_connection
from src.validation import validar_documento
from src.notifications import crear_notificacion

st.set_page_config(page_title="Documentos", page_icon="📎", layout="wide")
from src.ui import apply_styles

apply_styles()
init_db()
st.title("Validación documental")

conn = get_connection()
tramites = conn.execute("SELECT id, codigo, solicitante FROM tramites ORDER BY codigo").fetchall()
conn.close()

if not tramites:
    st.info("No hay trámites disponibles.")
else:
    opciones = {f"{row['codigo']} - {row['solicitante']}": row["id"] for row in tramites}
    seleccion = st.selectbox("Trámite", list(opciones.keys()))
    tramite_id = opciones[seleccion]
    archivo = st.file_uploader("Adjuntar documento PDF", type=["pdf"])
    if archivo:
        observaciones = validar_documento(archivo.name, archivo.size)
        if observaciones:
            for observacion in observaciones:
                st.error(observacion)
            crear_notificacion(
                "Documentos incompletos",
                f"El archivo adjunto al trámite {seleccion.split(' - ')[0]} presenta observaciones.",
                "documentos",
                tramite_id,
            )
        else:
            codigo = seleccion.split(" - ")[0]
            carpeta = ROOT / "uploads" / codigo
            carpeta.mkdir(parents=True, exist_ok=True)
            nombre_seguro = re.sub(r"[^A-Za-z0-9._-]", "_", Path(archivo.name).name)
            ruta = carpeta / nombre_seguro
            ruta.write_bytes(archivo.getbuffer())
            conn = get_connection()
            conn.execute(
                """INSERT INTO documentos
                (tramite_id, nombre_archivo, ruta_archivo, tipo_mime, tamano_bytes, valido)
                VALUES (?, ?, ?, ?, ?, 1)""",
                (tramite_id, nombre_seguro, str(ruta), archivo.type, archivo.size),
            )
            conn.commit()
            conn.close()
            st.success("Documento adjunto y organizado por código de trámite.")
