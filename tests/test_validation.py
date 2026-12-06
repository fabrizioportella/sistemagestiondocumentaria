from src.validation import validar_campos, validar_duplicado, validar_documento
from database.db import init_db, create_tramite


def test_required_fields():
    errores = validar_campos({
        "solicitante": "",
        "documento_identidad": "",
        "tipo_tramite": "",
        "descripcion": "",
        "fecha_registro": "2026-12-01",
        "fecha_limite": "2026-12-15",
        "area_responsable": "",
    })
    assert len(errores) >= 5


def test_duplicate_detection(tmp_path):
    db_path = tmp_path / "duplicate.db"
    init_db(db_path)
    datos = {
        "codigo": "MPY-TEST-000001",
        "solicitante": "Persona Prueba",
        "documento_identidad": "70000001",
        "tipo_tramite": "Pago de impuesto",
        "descripcion": "Solicitud repetida",
        "fecha_registro": "2026-12-01",
        "fecha_limite": "2026-12-15",
        "area_responsable": "Tributos",
        "estado": "Pendiente",
        "urgencia": "Alta",
    }
    create_tramite(datos, db_path)
    duplicado = validar_duplicado(datos, db_path)
    assert "duplicada" in duplicado


def test_document_extension_validation():
    observaciones = validar_documento("documento.exe", 100)
    assert observaciones
