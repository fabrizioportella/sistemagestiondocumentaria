import re
from pathlib import Path
from src.preprocessing import limpiar_texto


def extraer_texto_pdf(ruta):
    try:
        from PyPDF2 import PdfReader
    except ImportError:
        return ""
    try:
        reader = PdfReader(str(ruta))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    except Exception:
        return ""


def identificar_secciones(texto):
    cleaned = limpiar_texto(texto)
    formacion = []
    experiencia = []
    competencias = []
    tokens = cleaned.split()
    formacion_keywords = ["universidad", "instituto", "tecnico", "bachiller", "licenciado", "ingeniero", "administracion"]
    experiencia_keywords = ["experiencia", "trabajo", "cargo", "empresa", "municipalidad", "proyecto"]
    competencias_keywords = ["excel", "word", "sql", "python", "comunicacion", "atencion", "gestion", "documentos"]
    for token in tokens:
        if token in formacion_keywords:
            formacion.append(token)
        if token in experiencia_keywords:
            experiencia.append(token)
        if token in competencias_keywords:
            competencias.append(token)
    return {
        "formacion": sorted(set(formacion)),
        "experiencia": sorted(set(experiencia)),
        "competencias": sorted(set(competencias)),
    }


def calcular_coincidencia(texto, requisitos):
    texto_limpio = limpiar_texto(texto)
    tokens_requisitos = [
        limpiar_texto(item).strip()
        for item in re.split(r"[;,\n]", requisitos)
        if limpiar_texto(item).strip()
    ]
    coincidencias = [item for item in tokens_requisitos if item in texto_limpio]
    puntaje = (len(coincidencias) / len(tokens_requisitos) * 100) if tokens_requisitos else 0
    return round(puntaje, 2), coincidencias
