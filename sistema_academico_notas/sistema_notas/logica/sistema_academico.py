from logica.estudiante    import Estudiante
from logica.docente       import Docente
from logica.administrador import Administrador
from logica.encargado     import Encargado


class SistemaAcademico:
    """
    Clase gestora principal del Sistema de Gestión Académica y Seguimiento Estudiantil.
    Gestiona CRUD de usuarios y genera reportes por tipo.
    """

    def __init__(self, nombre_institucion):
        self.__nombre_institucion = nombre_institucion
        self.__usuarios           = []

    # ── Getters / Setters ─────────────────────────────────────────────
    def get_nombre_institucion(self):
        return self.__nombre_institucion

    def set_nombre_institucion(self, nombre):
        self.__nombre_institucion = nombre

    def get_usuarios(self):
        return list(self.__usuarios)

    # ── CRUD ──────────────────────────────────────────────────────────
    def agregar_usuario(self, usuario):
        """Agrega un usuario; evita duplicados por ID."""
        for u in self.__usuarios:
            if u.get_id_usuario() == usuario.get_id_usuario():
                raise ValueError(f"Ya existe un usuario con ID {usuario.get_id_usuario()}.")
        self.__usuarios.append(usuario)

    def eliminar_usuario(self, id_usuario):
        """Elimina el usuario con el ID indicado."""
        for i, u in enumerate(self.__usuarios):
            if u.get_id_usuario() == id_usuario:
                self.__usuarios.pop(i)
                return True
        return False

    def buscar_usuario(self, id_usuario):
        """Retorna el usuario con el ID indicado o None."""
        for u in self.__usuarios:
            if u.get_id_usuario() == id_usuario:
                return u
        return None

    def actualizar_usuario(self, id_usuario, **kwargs):
        """Actualiza atributos de un usuario existente usando sus setters."""
        u = self.buscar_usuario(id_usuario)
        if not u:
            raise ValueError(f"No existe usuario con ID {id_usuario}.")
        setter_map = {
            "nombre":              u.set_nombre,
            "apellido":            u.set_apellido,
            "correo":              u.set_correo,
            "estado":              u.set_estado,
            "grado":               u.set_grado,
            "historial_academico": u.set_historial_academico,
            "promedio":            u.set_promedio,
            "observacion":         u.set_observacion,
        }
        for campo, valor in kwargs.items():
            if campo in setter_map:
                setter_map[campo](valor)
        return u

    # ── Filtros / Reportes ────────────────────────────────────────────
    def listar_por_tipo(self, tipo: str) -> list:
        """Retorna usuarios filtrados por tipo (Estudiante, Docente, etc.)."""
        tipo_map = {
            "Estudiante":    Estudiante,
            "Docente":       Docente,
            "Administrador": Administrador,
            "Encargado":     Encargado,
        }
        clase = tipo_map.get(tipo)
        if not clase:
            raise ValueError(f"Tipo desconocido: {tipo}")
        return [u for u in self.__usuarios if isinstance(u, clase)]

    def listar_por_estado(self, estado: str) -> list:
        """Retorna usuarios con el estado indicado."""
        return [u for u in self.__usuarios if u.get_estado().lower() == estado.lower()]

    def promedio_general(self) -> float:
        """Calcula el promedio de notas de todos los usuarios."""
        if not self.__usuarios:
            return 0.0
        return round(sum(u.get_promedio() for u in self.__usuarios) / len(self.__usuarios), 2)

    def reporte_resumido(self) -> dict:
        """Retorna un diccionario con estadísticas básicas del sistema."""
        notas = [u.get_promedio() for u in self.__usuarios]
        return {
            "institucion":   self.__nombre_institucion,
            "total":         len(self.__usuarios),
            "estudiantes":   len(self.listar_por_tipo("Estudiante")),
            "docentes":      len(self.listar_por_tipo("Docente")),
            "administradores": len(self.listar_por_tipo("Administrador")),
            "encargados":    len(self.listar_por_tipo("Encargado")),
            "promedio":      round(sum(notas) / len(notas), 2) if notas else 0.0,
            "nota_max":      max(notas) if notas else 0.0,
            "nota_min":      min(notas) if notas else 0.0,
        }

    def mostrar_datos(self):
        """Imprime en consola todos los usuarios registrados."""
        print(f"\n=== Institución: {self.__nombre_institucion} ===")
        if not self.__usuarios:
            print("No hay usuarios registrados.")
            return
        for usuario in self.__usuarios:
            print(usuario)
