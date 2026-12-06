from src.notifications import crear_notificacion, get_notificaciones, marcar_leida
from database.db import init_db


def test_notification_crud(tmp_path):
    db_path = tmp_path / "notifications.db"
    init_db(db_path)
    notification_id = crear_notificacion(
        "Prueba", "Notificación de prueba", "informacion", None, db_path
    )
    notifications = get_notificaciones(db_path=db_path)
    assert any(item["id"] == notification_id for item in notifications)
    marcar_leida(notification_id, db_path)
    unread = get_notificaciones(True, db_path)
    assert all(item["id"] != notification_id for item in unread)
