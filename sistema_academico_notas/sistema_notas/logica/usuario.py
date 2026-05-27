from abc import ABC, abstractmethod


class Usuario(ABC):
    """
    Clase abstracta base para todos los tipos de usuario
    del Sistema de Gestión Académica y Seguimiento Estudiantil.
    """

    ESTADOS_VALIDOS = ["activo", "inactivo", "egresado", "suspendido"]

    def __init__(self, id_usuario, nombre, apellido, correo,
                 estado, grado, historial_academico, promedio, observacion):

        # Validaciones en el constructor
        if not isinstance(id_usuario, int) or id_usuario <= 0:
            raise ValueError("El ID debe ser un entero positivo.")
        if not nombre or not isinstance(nombre, str):
            raise ValueError("El nombre no puede estar vacío.")
        if not apellido or not isinstance(apellido, str):
            raise ValueError("El apellido no puede estar vacío.")
        if not isinstance(promedio, (int, float)) or promedio < 0 or promedio > 10:
            raise ValueError("La nota debe estar entre 0 y 10.")
        if estado.lower() not in self.ESTADOS_VALIDOS:
            raise ValueError(f"El estado debe ser uno de: {', '.join(self.ESTADOS_VALIDOS)}.")

        # Atributos privados — Encapsulamiento
        self.__id_usuario          = id_usuario
        self.__nombre              = nombre
        self.__apellido            = apellido
        self.__correo              = correo
        self.__estado              = estado
        self.__grado               = grado
        self.__historial_academico = historial_academico
        self.__promedio            = promedio
        self.__observacion         = observacion

    # ── Getters ──────────────────────────────────────────────────────
    def get_id_usuario(self):          return self.__id_usuario
    def get_nombre(self):              return self.__nombre
    def get_apellido(self):            return self.__apellido
    def get_correo(self):              return self.__correo
    def get_estado(self):              return self.__estado
    def get_grado(self):               return self.__grado
    def get_historial_academico(self): return self.__historial_academico
    def get_promedio(self):            return self.__promedio
    def get_observacion(self):         return self.__observacion
    def get_nombre_completo(self):     return f"{self.__nombre} {self.__apellido}"

    # ── Setters ──────────────────────────────────────────────────────
    def set_nombre(self, nombre):
        if not nombre or not isinstance(nombre, str):
            raise ValueError("El nombre no puede estar vacío.")
        self.__nombre = nombre

    def set_apellido(self, apellido):
        if not apellido or not isinstance(apellido, str):
            raise ValueError("El apellido no puede estar vacío.")
        self.__apellido = apellido

    def set_correo(self, correo):
        self.__correo = correo

    def set_estado(self, estado):
        if estado.lower() not in self.ESTADOS_VALIDOS:
            raise ValueError(f"Estado inválido. Valores permitidos: {', '.join(self.ESTADOS_VALIDOS)}.")
        self.__estado = estado

    def set_grado(self, grado):
        self.__grado = grado

    def set_historial_academico(self, historial):
        self.__historial_academico = historial

    def set_promedio(self, promedio):
        if not isinstance(promedio, (int, float)) or promedio < 0 or promedio > 10:
            raise ValueError("La nota debe estar entre 0 y 10.")
        self.__promedio = promedio

    def set_observacion(self, observacion):
        self.__observacion = observacion

    def asignarResponsable(self, responsable):
        """Asigna o cambia el responsable/tutor del usuario."""
        pass  # implementado en subclases que lo necesiten

    # ── Métodos abstractos (Polimorfismo) ────────────────────────────
    @abstractmethod
    def calcularCostoMatricula(self):
        """Calcula el costo de matrícula según el tipo de usuario."""
        pass

    @abstractmethod
    def generarReporte(self) -> str:
        """Genera un resumen textual del usuario para reportes."""
        pass

    @abstractmethod
    def to_dict(self) -> dict:
        """Serializa el objeto a diccionario para persistencia."""
        pass

    def __str__(self):
        return (
            f"[{self.__grado}] {self.get_nombre_completo()} | "
            f"Correo: {self.__correo} | "
            f"Nota: {self.__promedio} | "
            f"Estado: {self.__estado}"
        )
