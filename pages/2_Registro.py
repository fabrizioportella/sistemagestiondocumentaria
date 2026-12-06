import sys
from pathlib import Path
from datetime import date
import streamlit as st
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from database.db import init_db, get_tramites, generate_next_code, create_tramite, update_tramite, delete_tramite
from src.validation import validar_campos, validar_duplicado
from src.notifications import crear_notificacion
from src.classification import classify_text
from src.prioritization import predict_priority

st.set_page_config(page_title="Registro de trámites", page_icon="📝", layout="wide")
from src.ui import apply_styles

apply_styles()
init_db()
st.title("Registro de trámites")

tab_nuevo, tab_consulta = st.tabs(["Nuevo trámite", "Consultar y editar"])

with tab_nuevo:
    with st.form("nuevo_tramite", clear_on_submit=True):
        col1, col2, col3 = st.columns(3)
        with col1:
            solicitante = st.text_input("Nombre del solicitante")
            documento = st.text_input("Documento de identidad")
            tipo = st.selectbox("Tipo de trámite", [
                "Licencia de funcionamiento", "Certificado catastral", "Pago de impuesto",
                "Atención ciudadana", "Convocatoria de personal", "Mesa de partes",
            ])
        with col2:
            descripcion = st.text_area("Descripción de la solicitud")
            fecha_registro = st.date_input("Fecha de registro", date.today())
            fecha_limite = st.date_input("Fecha límite", date.today())
        with col3:
            area = st.selectbox("Área responsable", [
                "Licencias", "Catastro", "Tributos", "Servicios Públicos",
                "Recursos Humanos", "Mesa de Partes",
            ])
            estado = st.selectbox("Estado", ["Pendiente", "En proceso", "Finalizado", "Observado"])
            urgencia = st.selectbox("Urgencia", ["Alta", "Media", "Baja"])
        enviado = st.form_submit_button("Registrar trámite", use_container_width=True)

    if enviado:
        datos = {
            "codigo": generate_next_code(),
            "solicitante": solicitante,
            "documento_identidad": documento,
            "tipo_tramite": tipo,
            "descripcion": descripcion,
            "fecha_registro": fecha_registro.isoformat(),
            "fecha_limite": fecha_limite.isoformat(),
            "area_responsable": area,
            "estado": estado,
            "urgencia": urgencia,
        }
        errores = validar_campos(datos)
        duplicado = validar_duplicado(datos)
        if errores:
            for error in errores:
                st.error(error)
        elif duplicado:
            st.warning(duplicado)
        else:
            categoria, confianza, _ = classify_text(f"{tipo} {descripcion}")
            antiguedad = max((date.today() - fecha_registro).days, 0)
            restante = (fecha_limite - date.today()).days
            prioridad, probabilidades, _ = predict_priority(
                antiguedad, tipo, restante, urgencia, 5
            )
            datos.update({
                "categoria_ml": categoria,
                "confianza_ml": confianza,
                "prioridad_pred": prioridad,
                "probabilidad_prioridad": max(probabilidades.values()),
            })
            tramite_id = create_tramite(datos)
            crear_notificacion(
                "Nuevo trámite registrado",
                f"Se registró el trámite {datos['codigo']}.",
                "registro",
                tramite_id,
            )
            if prioridad == "Prioridad alta":
                crear_notificacion(
                    "Prioridad alta detectada",
                    f"El trámite {datos['codigo']} fue recomendado como prioridad alta.",
                    "prioridad",
                    tramite_id,
                )
            st.success(f"Trámite registrado: {datos['codigo']}")
            st.info(f"Clasificación: {categoria} ({confianza:.1%})")
            st.info(f"Prioridad recomendada: {prioridad}")

with tab_consulta:
    tramites = get_tramites()
    if not tramites:
        st.info("No hay trámites registrados.")
    else:
        df = pd.DataFrame(tramites)
        busqueda = st.text_input("Buscar por código, solicitante o descripción")
        estado_filtro = st.multiselect("Filtrar estado", ["Pendiente", "En proceso", "Finalizado", "Observado"])
        filtrados = df.copy()
        if busqueda:
            mask = filtrados.astype(str).apply(lambda col: col.str.contains(busqueda, case=False, na=False)).any(axis=1)
            filtrados = filtrados[mask]
        if estado_filtro:
            filtrados = filtrados[filtrados["estado"].isin(estado_filtro)]
        st.dataframe(
            filtrados[["id", "codigo", "solicitante", "tipo_tramite", "fecha_limite",
                       "area_responsable", "estado", "urgencia", "categoria_ml", "prioridad_pred"]],
            use_container_width=True,
            hide_index=True,
        )
        tramite_id = st.number_input("ID del trámite", min_value=1, step=1)
        seleccionado = next((item for item in tramites if item["id"] == int(tramite_id)), None)
        if seleccionado:
            with st.expander("Editar trámite seleccionado"):
                nuevo_estado = st.selectbox("Estado", ["Pendiente", "En proceso", "Finalizado", "Observado"],
                                            index=["Pendiente", "En proceso", "Finalizado", "Observado"].index(seleccionado["estado"]))
                nueva_fecha = st.date_input("Fecha límite", date.fromisoformat(seleccionado["fecha_limite"]))
                nueva_area = st.text_input("Área responsable", seleccionado["area_responsable"])
                nueva_urgencia = st.selectbox("Urgencia", ["Alta", "Media", "Baja"],
                                              index=["Alta", "Media", "Baja"].index(seleccionado["urgencia"]))
                c1, c2 = st.columns(2)
                with c1:
                    if st.button("Guardar cambios"):
                        seleccionado.update({
                            "fecha_limite": nueva_fecha.isoformat(),
                            "area_responsable": nueva_area,
                            "estado": nuevo_estado,
                            "urgencia": nueva_urgencia,
                        })
                        update_tramite(seleccionado["id"], seleccionado)
                        crear_notificacion(
                            "Estado actualizado",
                            f"El trámite {seleccionado['codigo']} cambió a {nuevo_estado}.",
                            "estado",
                            seleccionado["id"],
                        )
                        if nuevo_estado == "Finalizado":
                            crear_notificacion(
                                "Trámite finalizado",
                                f"Se finalizó el trámite {seleccionado['codigo']}.",
                                "finalizacion",
                                seleccionado["id"],
                            )
                        st.success("Cambios guardados.")
                        st.rerun()
                with c2:
                    if st.button("Eliminar trámite", type="secondary"):
                        delete_tramite(seleccionado["id"])
                        st.success("Trámite eliminado.")
                        st.rerun()
