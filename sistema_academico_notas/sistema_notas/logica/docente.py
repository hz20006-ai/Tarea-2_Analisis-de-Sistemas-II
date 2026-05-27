from logica.usuario import Usuario


class Docente(Usuario):
    """
    Subclase de Usuario que representa a un Docente.
    Gestiona código de empleado, especialidad, tipo de contrato y cursos asignados.
    """

    CONTRATOS_VALIDOS = ["tiempo completo", "medio tiempo", "por hora"]

    def __init__(self, *args, codigo_empleado, especialidad, tipo_contrato):
        super().__init__(*args)
        self.__codigo_empleado = codigo_empleado
        self.__especialidad    = especialidad
        self.__tipo_contrato   = tipo_contrato  # "Tiempo completo" | "Medio tiempo" | "Por hora"

    # ── Getters ──────────────────────────────────────────────────────
    def get_codigo_empleado(self):  return self.__codigo_empleado
    def get_especialidad(self):     return self.__especialidad
    def get_tipo_contrato(self):    return self.__tipo_contrato

    # ── Setters ──────────────────────────────────────────────────────
    def set_codigo_empleado(self, c):
        if not c:
            raise ValueError("El código de empleado no puede estar vacío.")
        self.__codigo_empleado = c

    def set_especialidad(self, e):  self.__especialidad = e

    def set_tipo_contrato(self, t):
        if t.lower() not in self.CONTRATOS_VALIDOS:
            raise ValueError(f"Contrato inválido. Use: {', '.join(self.CONTRATOS_VALIDOS)}")
        self.__tipo_contrato = t

    def registrarCapacitacion(self) -> str:
        return "Capacitación docente registrada en historial."

    # ── Polimorfismo ─────────────────────────────────────────────────
    def calcularCostoMatricula(self) -> float:
        """Salario base según contrato + bono por promedio de evaluación."""
        base = {"tiempo completo": 800, "medio tiempo": 400, "por hora": 200}
        salario_base = base.get(self.__tipo_contrato.lower(), 300)
        return round(salario_base + (self.get_promedio() * 10), 2)

    def generarReporte(self) -> str:
        return (
            f"REPORTE DOCENTE\n"
            f"Nombre: {self.get_nombre_completo()}\n"
            f"Código: {self.__codigo_empleado} | Contrato: {self.__tipo_contrato}\n"
            f"Especialidad: {self.__especialidad}\n"
            f"Evaluación: {self.get_promedio()} | Estado: {self.get_estado()}\n"
            f"Historial: {self.get_historial_academico()}"
        )

    def to_dict(self) -> dict:
        return {
            "tipo":               "Docente",
            "id":                 self.get_id_usuario(),
            "nombre":             self.get_nombre(),
            "apellido":           self.get_apellido(),
            "correo":             self.get_correo(),
            "estado":             self.get_estado(),
            "grado":              self.get_grado(),
            "historial_academico": self.get_historial_academico(),
            "promedio":           self.get_promedio(),
            "observacion":        self.get_observacion(),
            "matricula":          self.__codigo_empleado,
            "extra":              self.__especialidad,
        }
