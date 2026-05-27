"""
datos_usuarios.py
=================
Capa de compatibilidad: las interfaces siguen llamando a cargar_datos()
y guardar_datos(), pero ahora operan sobre SQLite vía database.py.
"""

from Datos.database import get_db


def cargar_datos() -> list[dict]:
    """Lee todos los registros académicos de la BD."""
    return get_db().listar_academicos()


def guardar_datos(datos: list[dict]):
    """
    Sincroniza la lista completa con la BD:
    - Actualiza los existentes (por id).
    - Inserta los nuevos (sin id o id=0).
    - No elimina automáticamente (usa db.eliminar_academico para eso).
    """
    db = get_db()
    for u in datos:
        if u.get("id"):
            db.actualizar_academico({
                "id":                   u.get("id"),
                "nombre":               u.get("nombre", ""),
                "apellido":             u.get("apellido", ""),
                "tipo":                 u.get("tipo", "Estudiante"),
                "correo":               u.get("correo", ""),
                "estado":               u.get("estado", "activo"),
                "grado":                u.get("grado", ""),
                "historial_academico":  u.get("historial_academico", ""),
                "promedio":             float(u.get("promedio", 0)),
                "observacion":          u.get("observacion", ""),
                "matricula":            u.get("matricula", ""),
                "extra":                u.get("extra", ""),
            })
        else:
            db.agregar_academico({
                "nombre":               u.get("nombre", ""),
                "apellido":             u.get("apellido", ""),
                "tipo":                 u.get("tipo", "Estudiante"),
                "correo":               u.get("correo", ""),
                "estado":               u.get("estado", "activo"),
                "grado":                u.get("grado", ""),
                "historial_academico":  u.get("historial_academico", ""),
                "promedio":             float(u.get("promedio", 0)),
                "observacion":          u.get("observacion", ""),
                "matricula":            u.get("matricula", ""),
                "extra":                u.get("extra", ""),
            })
