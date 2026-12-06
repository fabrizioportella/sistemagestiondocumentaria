import re
from datetime import date
from pathlib import Path
from database.db import get_connection

ALLOWED_EXTENSIONS = {".pdf"}
MAX_FILE_BYTES = 10 * 1024 * 1024


def validar_campos(datos):
    errores = []
    obligatorios = {
        "solicitante": "Nombre del solicitante",
        "documento_identidad": "Documento de identidad",
        "tipo_tramite": "Tipo de trámite",
        "descripcion": "Descripción",
        "fecha_limite": "Fecha límite",
        "area_responsable": "Área responsable",
    }
    for key, label in obligatorios.items():
        if not str(datos.get(key, "")).strip():
            errores.append(f"Campo obligatorio vacío: {label}.")
    documento = str(datos.get("documento_identidad", "")).strip()
    if documento and not re.fullmatch(r"[A-Za-z0-9\-]{8,12}", documento):
        errores.append("El documento de identidad debe tener entre 8 y 12 caracteres alfanuméricos.")
    try:
        limite = date.fromisoformat(str(datos["fecha_limite"]))
        registro = date.fromisoformat(str(datos["fecha_registro"]))
        if limite < registro:
            errores.append("La fecha límite no puede ser anterior a la fecha de registro.")
    except (KeyError, ValueError):
        errores.append("Las fechas deben tener un formato válido.")
    return errores


def validar_duplicado(datos, db_path=None):
    conn = get_connection(db_path)
    row = conn.execute(
        """SELECT codigo, solicitante FROM tramites
        WHERE documento_identidad = ? AND tipo_tramite = ? AND descripcion = ?""",
        (datos["documento_identidad"], datos["tipo_tramite"], datos["descripcion"]),
    ).fetchone()
    conn.close()
    if row:
        return f"Posible solicitud duplicada: ya existe el trámite {row['codigo']}."
    return None


def validar_documento(nombre_archivo, tamano_bytes, contenido=None):
    observaciones = []
    nombre = Path(nombre_archivo).name
    extension = Path(nombre).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        observaciones.append("Archivo no permitido. Solo se aceptan archivos PDF.")
    if tamano_bytes <= 0:
        observaciones.append("El archivo PDF está vacío.")
    elif tamano_bytes > MAX_FILE_BYTES:
        observaciones.append("El archivo excede el límite permitido de 10 MB.")
    if contenido is not None and len(contenido) == 0:
        observaciones.append("El PDF no contiene datos legibles.")
    if not re.match(r"^[\w.\- ]+$", nombre, re.ASCII):
        observaciones.append("El nombre del archivo contiene caracteres inseguro o no permitidos.")
    return observaciones
