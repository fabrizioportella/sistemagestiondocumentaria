from pathlib import Path
import sqlite3

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "sigdtm.db"
SCHEMA_PATH = BASE_DIR / "database" / "schema.sql"


def get_connection(db_path=None):
    path = Path(db_path) if db_path else DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path), timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(db_path=None):
    conn = get_connection(db_path)
    conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
    conn.commit()
    conn.close()


def seed_demo(db_path=None):
    conn = get_connection(db_path)
    init_db(db_path)
    conn = get_connection(db_path)
    if conn.execute("SELECT COUNT(*) FROM tramites").fetchone()[0] == 0:
        conn.executemany(
            """INSERT INTO tramites
            (codigo, solicitante, documento_identidad, tipo_tramite, descripcion,
             fecha_registro, fecha_limite, area_responsable, estado, urgencia,
             categoria_ml, confianza_ml, prioridad_pred)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            [
                ("MPY-2026-000001", "Persona Ficticia 01", "70000001", "Licencia de funcionamiento",
                 "Solicitud de licencia para un pequeño comercio.", "2026-11-20", "2026-12-20",
                 "Licencias", "Pendiente", "Media", "Licencias de funcionamiento", 0.82, "Prioridad media"),
                ("MPY-2026-000002", "Persona Ficticia 02", "70000002", "Certificado catastral",
                 "Solicitud de certificado de posesión de predio.", "2026-11-25", "2026-12-12",
                 "Catastro", "En proceso", "Alta", "Catastro y certificados de posesión", 0.88, "Prioridad alta"),
                ("MPY-2026-000003", "Persona Ficticia 03", "70000003", "Pago de impuesto",
                 "Consulta sobre deuda tributaria municipal.", "2026-11-15", "2026-12-05",
                 "Tributos", "Observado", "Alta", "Administración tributaria", 0.79, "Prioridad alta"),
                ("MPY-2026-000004", "Persona Ficticia 04", "70000004", "Atención ciudadana",
                 "Reporte de mantenimiento en vía pública.", "2026-12-01", "2026-12-15",
                 "Servicios Públicos", "Pendiente", "Baja", "Atención ciudadana", 0.76, "Prioridad baja"),
                ("MPY-2026-000005", "Persona Ficticia 05", "70000005", "Convocatoria de personal",
                 "Consulta sobre requisitos de selección.", "2026-12-02", "2026-12-18",
                 "Recursos Humanos", "En proceso", "Media", "Recursos humanos", 0.74, "Prioridad media"),
                ("MPY-2026-000006", "Persona Ficticia 06", "70000006", "Mesa de partes",
                 "Presentación de escrito administrativo.", "2026-12-03", "2026-12-28",
                 "Mesa de Partes", "Finalizado", "Baja", "Otros trámites", 0.70, "Prioridad baja"),
            ],
        )
    if conn.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0] == 0:
        conn.executemany(
            "INSERT INTO usuarios (nombre, usuario, rol) VALUES (?, ?, ?)",
            [("Administrador Municipal", "admin", "administrador"),
             ("Trabajador Municipal", "trabajador", "trabajador"),
             ("Comité de Selección", "comite", "comite")],
        )
    if conn.execute("SELECT COUNT(*) FROM convocatorias").fetchone()[0] == 0:
        conn.execute(
            """INSERT INTO convocatorias
            (titulo, area, descripcion, requisitos, fecha_apertura, fecha_cierre)
            VALUES (?, ?, ?, ?, ?, ?)""",
            ("Asistente administrativo", "Administración",
             "Apoyo en gestión documental y atención de trámites.", 
             "administración; Excel; atención al usuario; 2 años de experiencia",
             "2026-12-01", "2026-12-20"),
        )
    conn.commit()
    conn.close()


def generate_next_code(db_path=None):
    conn = get_connection(db_path)
    year = "2026"
    row = conn.execute(
        "SELECT COUNT(*) FROM tramites"
    ).fetchone()
    codigo = f"MPY-{year}-{int(row[0]) + 1:06d}"
    conn.close()
    return codigo


def create_tramite(datos, db_path=None):
    conn = get_connection(db_path)
    cur = conn.execute(
        """INSERT INTO tramites
        (codigo, solicitante, documento_identidad, tipo_tramite, descripcion,
         fecha_registro, fecha_limite, area_responsable, estado, urgencia,
         categoria_ml, confianza_ml, prioridad_pred, probabilidad_prioridad)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            datos["codigo"], datos["solicitante"], datos["documento_identidad"],
            datos["tipo_tramite"], datos["descripcion"], datos["fecha_registro"],
            datos["fecha_limite"], datos["area_responsable"], datos["estado"],
            datos["urgencia"], datos.get("categoria_ml"), datos.get("confianza_ml"),
            datos.get("prioridad_pred"), datos.get("probabilidad_prioridad"),
        ),
    )
    tramite_id = cur.lastrowid
    conn.commit()
    conn.close()
    return tramite_id


def get_tramites(db_path=None):
    conn = get_connection(db_path)
    rows = conn.execute("SELECT * FROM tramites ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(row) for row in rows]


def update_tramite(tramite_id, datos, db_path=None):
    conn = get_connection(db_path)
    estado_anterior = conn.execute(
        "SELECT estado FROM tramites WHERE id = ?", (tramite_id,)
    ).fetchone()
    conn.execute(
        """UPDATE tramites SET solicitante=?, documento_identidad=?, tipo_tramite=?,
        descripcion=?, fecha_limite=?, area_responsable=?, estado=?, urgencia=?,
        categoria_ml=?, confianza_ml=?, prioridad_pred=?, probabilidad_prioridad=?,
        updated_at=CURRENT_TIMESTAMP WHERE id=?""",
        (
            datos["solicitante"], datos["documento_identidad"], datos["tipo_tramite"],
            datos["descripcion"], datos["fecha_limite"], datos["area_responsable"],
            datos["estado"], datos["urgencia"], datos.get("categoria_ml"),
            datos.get("confianza_ml"), datos.get("prioridad_pred"),
            datos.get("probabilidad_prioridad"), tramite_id,
        ),
    )
    if estado_anterior and estado_anterior["estado"] != datos["estado"]:
        conn.execute(
            "INSERT INTO historial_estados (tramite_id, estado_anterior, estado_nuevo, observacion) VALUES (?, ?, ?, ?)",
            (tramite_id, estado_anterior["estado"], datos["estado"], "Actualización realizada desde SIGDTM"),
        )
    conn.commit()
    conn.close()


def delete_tramite(tramite_id, db_path=None):
    conn = get_connection(db_path)
    conn.execute("DELETE FROM tramites WHERE id = ?", (tramite_id,))
    conn.commit()
    conn.close()
