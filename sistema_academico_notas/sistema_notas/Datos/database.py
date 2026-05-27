"""
database.py
===========
Gestión completa de la base de datos SQLite del sistema académico.

Tablas:
  - usuarios_academicos : registro académico (antes usuarios.json)
  - usuarios_sistema    : credenciales de acceso con password hasheado
  - log_accesos         : historial de inicios de sesión

Uso:
    from Datos.database import Database
    db = Database()
    usuario = db.autenticar("admin", "admin123")
"""

import sqlite3
import hashlib
import os
import json
from datetime import datetime

# Ruta de la BD junto a este archivo
_DIR     = os.path.dirname(os.path.abspath(__file__))
DB_PATH  = os.path.join(_DIR, "sistema_academico.db")


# ── Utilidades de hash ────────────────────────────────────────────────
def _hash_password(password: str) -> str:
    """SHA-256 del password (compatible sin dependencias externas)."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def _verificar_password(password: str, hashed: str) -> bool:
    return _hash_password(password) == hashed


# ── Clase principal ───────────────────────────────────────────────────
class Database:
    def __init__(self):
        self.db_path = DB_PATH
        self._conectar()
        self._crear_tablas()
        self._poblar_datos_iniciales()

    # ── Conexión ──────────────────────────────────────────────────────
    def _conectar(self):
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row          # resultados como dict
        self.conn.execute("PRAGMA journal_mode=WAL") # escrituras concurrentes
        self.conn.execute("PRAGMA foreign_keys=ON")

    def cerrar(self):
        if self.conn:
            self.conn.close()

    # ── Creación de tablas ────────────────────────────────────────────
    def _crear_tablas(self):
        cur = self.conn.cursor()

        cur.executescript("""
        -- ── Tabla de registro académico ──────────────────────────────
        CREATE TABLE IF NOT EXISTS usuarios_academicos (
            id                  INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre              TEXT    NOT NULL,
            apellido            TEXT    DEFAULT '',
            tipo                TEXT    NOT NULL
                                CHECK(tipo IN ('Estudiante','Docente','Administrador','Encargado')),
            correo              TEXT    DEFAULT '',
            estado              TEXT    DEFAULT 'activo'
                                CHECK(estado IN ('activo','inactivo','egresado','suspendido')),
            grado               TEXT    DEFAULT '',
            historial_academico TEXT    DEFAULT '',
            promedio            REAL    DEFAULT 0.0
                                CHECK(promedio >= 0 AND promedio <= 10),
            observacion         TEXT    DEFAULT '',
            matricula           TEXT    DEFAULT '',
            extra               TEXT    DEFAULT '',
            fecha_registro      TEXT    DEFAULT (datetime('now','localtime'))
        );

        -- ── Tabla de credenciales del sistema ─────────────────────────
        CREATE TABLE IF NOT EXISTS usuarios_sistema (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario          TEXT    NOT NULL UNIQUE,
            password_hash    TEXT    NOT NULL,
            rol              TEXT    NOT NULL
                             CHECK(rol IN ('Administrador','Docente','Estudiante','Encargado')),
            nombre           TEXT    NOT NULL,
            id_referencia    INTEGER,                -- FK a usuarios_academicos.id
            cursos           TEXT    DEFAULT '[]',   -- JSON list para docentes
            estudiante_id    INTEGER DEFAULT NULL,   -- para encargados
            estudiante_nombre TEXT   DEFAULT NULL,
            activo           INTEGER DEFAULT 1,
            ultimo_acceso    TEXT    DEFAULT NULL,
            FOREIGN KEY (id_referencia) REFERENCES usuarios_academicos(id)
                ON DELETE SET NULL
        );

        -- ── Log de accesos ─────────────────────────────────────────────
        CREATE TABLE IF NOT EXISTS log_accesos (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario      TEXT    NOT NULL,
            fecha        TEXT    DEFAULT (datetime('now','localtime')),
            exitoso      INTEGER NOT NULL,            -- 1=éxito, 0=fallo
            ip_host      TEXT    DEFAULT 'local'
        );
        """)

        self.conn.commit()

    # ── Datos iniciales ───────────────────────────────────────────────
    def _poblar_datos_iniciales(self):
        """Inserta datos de ejemplo solo si las tablas están vacías."""
        cur = self.conn.cursor()

        # ── usuarios_academicos ───────────────────────────────────────
        if cur.execute("SELECT COUNT(*) FROM usuarios_academicos").fetchone()[0] == 0:
            academicos = [
                (1, "Ana",    "García",  "Estudiante",    "ana.garcia@colegio.edu",    "activo",
                 "9° Grado",       "Sin materias reprobadas. Participación en feria científica 2024.",
                 8.5, "Estudiante destacada en ciencias.",   "2024-0001", "Matemáticas, Ciencias, Historia"),
                (2, "Carlos", "Mendoza", "Docente",       "c.mendoza@colegio.edu",     "activo",
                 "Licenciatura en Matemáticas",
                 "10 años de experiencia. Capacitación en pedagogía 2023.",
                 9.2, "Docente con evaluación excelente.",   "D-001",     "Matemáticas y Física"),
                (3, "María",  "López",   "Administrador", "m.lopez@colegio.edu",       "activo",
                 "Maestría en Administración Educativa",
                 "Responsable del módulo de inscripciones 2022-2024.",
                 8.0, "Administra el sistema desde 2022.",   "3-Total",   "Dirección Académica"),
            ]
            cur.executemany("""
                INSERT INTO usuarios_academicos
                    (id, nombre, apellido, tipo, correo, estado, grado,
                     historial_academico, promedio, observacion, matricula, extra)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
            """, academicos)

        # ── usuarios_sistema (credenciales) ───────────────────────────
        if cur.execute("SELECT COUNT(*) FROM usuarios_sistema").fetchone()[0] == 0:
            creds = [
                ("admin",      "admin123",  "Administrador", "María López",    3, "[]",     None,  None),
                ("cmendoza",   "prof123",   "Docente",       "Carlos Mendoza", 2,
                 '["Matemáticas","Física"]',                                   None,  None),
                ("agarcia",    "est123",    "Estudiante",    "Ana García",     1, "[]",     None,  None),
                ("encargado1", "enc123",    "Encargado",     "Roberto García", 1, "[]",     1,    "Ana García"),
            ]
            for usuario, pwd, rol, nombre, id_ref, cursos, est_id, est_nom in creds:
                cur.execute("""
                    INSERT INTO usuarios_sistema
                        (usuario, password_hash, rol, nombre, id_referencia,
                         cursos, estudiante_id, estudiante_nombre)
                    VALUES (?,?,?,?,?,?,?,?)
                """, (usuario, _hash_password(pwd), rol, nombre, id_ref,
                      cursos, est_id, est_nom))

        self.conn.commit()

    # ══════════════════════════════════════════════════════════════════
    #  API  CREDENCIALES / AUTENTICACIÓN
    # ══════════════════════════════════════════════════════════════════

    def autenticar(self, usuario: str, password: str) -> dict | None:
        """
        Verifica credenciales.
        Retorna dict con datos del usuario o None si falla.
        """
        cur = self.conn.cursor()
        fila = cur.execute(
            "SELECT * FROM usuarios_sistema WHERE usuario=? AND activo=1",
            (usuario,)
        ).fetchone()

        if not fila or not _verificar_password(password, fila["password_hash"]):
            self._registrar_log(usuario, exitoso=False)
            return None

        # Actualizar último acceso
        cur.execute(
            "UPDATE usuarios_sistema SET ultimo_acceso=? WHERE usuario=?",
            (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), usuario)
        )
        self.conn.commit()
        self._registrar_log(usuario, exitoso=True)

        datos = dict(fila)
        datos["cursos"] = json.loads(datos.get("cursos") or "[]")
        return datos

    def crear_usuario_sistema(self, usuario: str, password: str, rol: str,
                               nombre: str, id_referencia: int = None,
                               cursos: list = None,
                               estudiante_id: int = None,
                               estudiante_nombre: str = None) -> bool:
        """Crea un nuevo usuario del sistema. Retorna True si tuvo éxito."""
        try:
            self.conn.execute("""
                INSERT INTO usuarios_sistema
                    (usuario, password_hash, rol, nombre, id_referencia,
                     cursos, estudiante_id, estudiante_nombre)
                VALUES (?,?,?,?,?,?,?,?)
            """, (usuario, _hash_password(password), rol, nombre, id_referencia,
                  json.dumps(cursos or []),
                  estudiante_id, estudiante_nombre))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False  # usuario duplicado

    def cambiar_password(self, usuario: str, password_actual: str,
                          nueva_password: str) -> bool:
        """Cambia la contraseña verificando la actual. Retorna True si OK."""
        if not self.autenticar(usuario, password_actual):
            return False
        self.conn.execute(
            "UPDATE usuarios_sistema SET password_hash=? WHERE usuario=?",
            (_hash_password(nueva_password), usuario)
        )
        self.conn.commit()
        return True

    def cambiar_password_admin(self, usuario: str, nueva_password: str) -> bool:
        """Cambia la contraseña sin verificar la actual (solo admins)."""
        cur = self.conn.execute(
            "UPDATE usuarios_sistema SET password_hash=? WHERE usuario=?",
            (_hash_password(nueva_password), usuario)
        )
        self.conn.commit()
        return cur.rowcount > 0

    def listar_usuarios_sistema(self) -> list[dict]:
        """Retorna todos los usuarios del sistema (sin el hash)."""
        filas = self.conn.execute("""
            SELECT id, usuario, rol, nombre, id_referencia,
                   cursos, activo, ultimo_acceso,
                   estudiante_id, estudiante_nombre
            FROM usuarios_sistema ORDER BY id
        """).fetchall()
        result = []
        for f in filas:
            d = dict(f)
            d["cursos"] = json.loads(d.get("cursos") or "[]")
            result.append(d)
        return result

    def desactivar_usuario(self, usuario: str) -> bool:
        cur = self.conn.execute(
            "UPDATE usuarios_sistema SET activo=0 WHERE usuario=?", (usuario,)
        )
        self.conn.commit()
        return cur.rowcount > 0

    def activar_usuario(self, usuario: str) -> bool:
        cur = self.conn.execute(
            "UPDATE usuarios_sistema SET activo=1 WHERE usuario=?", (usuario,)
        )
        self.conn.commit()
        return cur.rowcount > 0

    def eliminar_usuario_sistema(self, usuario: str) -> bool:
        cur = self.conn.execute(
            "DELETE FROM usuarios_sistema WHERE usuario=?", (usuario,)
        )
        self.conn.commit()
        return cur.rowcount > 0

    # ══════════════════════════════════════════════════════════════════
    #  API  USUARIOS ACADÉMICOS (CRUD)
    # ══════════════════════════════════════════════════════════════════

    def listar_academicos(self) -> list[dict]:
        filas = self.conn.execute(
            "SELECT * FROM usuarios_academicos ORDER BY id"
        ).fetchall()
        return [dict(f) for f in filas]

    def obtener_academico(self, id_: int) -> dict | None:
        fila = self.conn.execute(
            "SELECT * FROM usuarios_academicos WHERE id=?", (id_,)
        ).fetchone()
        return dict(fila) if fila else None

    def agregar_academico(self, datos: dict) -> bool:
        try:
            self.conn.execute("""
                INSERT INTO usuarios_academicos
                    (nombre, apellido, tipo, correo, estado, grado,
                     historial_academico, promedio, observacion, matricula, extra)
                VALUES (:nombre,:apellido,:tipo,:correo,:estado,:grado,
                        :historial_academico,:promedio,:observacion,:matricula,:extra)
            """, datos)
            self.conn.commit()
            return True
        except sqlite3.IntegrityError as e:
            print(f"[DB] Error al agregar académico: {e}")
            return False

    def actualizar_academico(self, datos: dict) -> bool:
        cur = self.conn.execute("""
            UPDATE usuarios_academicos SET
                nombre=:nombre, apellido=:apellido, tipo=:tipo,
                correo=:correo, estado=:estado, grado=:grado,
                historial_academico=:historial_academico,
                promedio=:promedio, observacion=:observacion,
                matricula=:matricula, extra=:extra
            WHERE id=:id
        """, datos)
        self.conn.commit()
        return cur.rowcount > 0

    def eliminar_academico(self, id_: int) -> bool:
        cur = self.conn.execute(
            "DELETE FROM usuarios_academicos WHERE id=?", (id_,)
        )
        self.conn.commit()
        return cur.rowcount > 0

    # ══════════════════════════════════════════════════════════════════
    #  API  LOG DE ACCESOS
    # ══════════════════════════════════════════════════════════════════

    def _registrar_log(self, usuario: str, exitoso: bool):
        self.conn.execute(
            "INSERT INTO log_accesos (usuario, exitoso) VALUES (?,?)",
            (usuario, 1 if exitoso else 0)
        )
        self.conn.commit()

    def obtener_log(self, limite: int = 50) -> list[dict]:
        filas = self.conn.execute(
            "SELECT * FROM log_accesos ORDER BY id DESC LIMIT ?", (limite,)
        ).fetchall()
        return [dict(f) for f in filas]

    # ══════════════════════════════════════════════════════════════════
    #  Migración desde JSON (compatibilidad)
    # ══════════════════════════════════════════════════════════════════

    def migrar_desde_json(self, path_usuarios: str, path_sistema: str):
        """
        Importa datos desde los JSON anteriores a la BD.
        Solo inserta si no existe conflicto.
        """
        if os.path.exists(path_usuarios):
            with open(path_usuarios, encoding="utf-8") as f:
                for u in json.load(f):
                    try:
                        self.conn.execute("""
                            INSERT OR IGNORE INTO usuarios_academicos
                                (id, nombre, apellido, tipo, correo, estado, grado,
                                 historial_academico, promedio, observacion, matricula, extra)
                            VALUES (:id,:nombre,:apellido,:tipo,:correo,:estado,:grado,
                                    :historial_academico,:promedio,:observacion,:matricula,:extra)
                        """, {**u, "historial_academico": u.get("historial_academico",""),
                              "extra": u.get("extra","")})
                    except Exception as e:
                        print(f"[migrar] academico id={u.get('id')}: {e}")
            self.conn.commit()
            print(f"[DB] Migración académicos completada.")

        if os.path.exists(path_sistema):
            with open(path_sistema, encoding="utf-8") as f:
                for u in json.load(f):
                    try:
                        self.conn.execute("""
                            INSERT OR IGNORE INTO usuarios_sistema
                                (usuario, password_hash, rol, nombre, id_referencia,
                                 cursos, estudiante_id, estudiante_nombre)
                            VALUES (?,?,?,?,?,?,?,?)
                        """, (u["usuario"], _hash_password(u["password"]),
                              u["rol"], u["nombre"],
                              u.get("id_referencia"),
                              json.dumps(u.get("cursos", [])),
                              u.get("estudiante_id"),
                              u.get("estudiante_nombre")))
                    except Exception as e:
                        print(f"[migrar] usuario {u.get('usuario')}: {e}")
            self.conn.commit()
            print(f"[DB] Migración usuarios sistema completada.")


# ── Instancia global (singleton ligero) ───────────────────────────────
_instancia: Database | None = None

def get_db() -> Database:
    """Devuelve la instancia global de la BD (la crea si no existe)."""
    global _instancia
    if _instancia is None:
        _instancia = Database()
    return _instancia
