from database.db import get_connection


def crear_notificacion(titulo, mensaje, tipo="informacion", tramite_id=None, db_path=None):
    conn = get_connection(db_path)
    cur = conn.execute(
        """INSERT INTO notificaciones (tramite_id, titulo, mensaje, tipo)
        VALUES (?, ?, ?, ?)""",
        (tramite_id, titulo, mensaje, tipo),
    )
    conn.commit()
    notification_id = cur.lastrowid
    conn.close()
    return notification_id


def get_notificaciones(solo_no_leidas=False, db_path=None):
    conn = get_connection(db_path)
    sql = "SELECT * FROM notificaciones"
    params = ()
    if solo_no_leidas:
        sql += " WHERE leida = 0"
    sql += " ORDER BY created_at DESC"
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def marcar_leida(notification_id, db_path=None):
    conn = get_connection(db_path)
    conn.execute("UPDATE notificaciones SET leida = 1 WHERE id = ?", (notification_id,))
    conn.commit()
    conn.close()
