import sys
from pathlib import Path
import streamlit as st
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.notifications import get_notificaciones, marcar_leida

st.set_page_config(page_title="Notificaciones", page_icon="🔔", layout="wide")
from src.ui import apply_styles

apply_styles()
st.title("Centro de notificaciones")

solo_no_leidas = st.toggle("Mostrar solo no leídas", value=False)
notificaciones = get_notificaciones(solo_no_leidas)
if not notificaciones:
    st.info("No hay notificaciones.")
else:
    df = pd.DataFrame(notificaciones)
    for item in notificaciones:
        with st.container(border=True):
            c1, c2 = st.columns([5, 1])
            with c1:
                st.markdown(f"**{item['titulo']}**")
                st.write(item["mensaje"])
                st.caption(f"{item['tipo']} · {item['created_at']}")
            with c2:
                if not item["leida"]:
                    if st.button("Marcar leída", key=f"leer_{item['id']}"):
                        marcar_leida(item["id"])
                        st.rerun()
