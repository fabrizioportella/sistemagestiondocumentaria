import sys
from pathlib import Path
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

st.set_page_config(page_title="Dashboard", page_icon="📊", layout="wide")
from src.ui import apply_styles

apply_styles()
st.title("Dashboard administrativo")
st.info("El dashboard principal se muestra al iniciar SIGDTM. Use el menú lateral para navegar.")
