from database.db import init_db, create_tramite, get_tramites, seed_demo


def test_init_and_seed(tmp_path):
    db_path = tmp_path / "test.db"
    init_db(db_path)
    seed_demo(db_path)
    tramites = get_tramites(db_path)
    assert len(tramites) >= 6


def test_crud_tramite(tmp_path):
    db_path = tmp_path / "crud.db"
    init_db(db_path)
    datos = {
        "codigo": "MPY-TEST-000001",
        "solicitante": "Persona Prueba",
        "documento_identidad": "70000001",
        "tipo_tramite": "Mesa de partes",
        "descripcion": "Prueba de registro",
        "fecha_registro": "2026-12-01",
        "fecha_limite": "2026-12-15",
        "area_responsable": "Mesa de Partes",
        "estado": "Pendiente",
        "urgencia": "Baja",
    }
    create_tramite(datos, db_path)
    rows = get_tramites(db_path)
    assert rows[0]["codigo"] == "MPY-TEST-000001"
