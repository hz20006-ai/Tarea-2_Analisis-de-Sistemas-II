from logica.usuario import Usuario


class Estudiante(Usuario):
    """
    Subclase de Usuario que representa a un Estudiante regular.
    Gestiona matrícula, sección y cursos inscritos.
    """

    def __init__(self, *args, matricula, seccion, cursos_inscritos):
        super().__init__(*args)
        self.__matricula        = matricula
        self.__seccion          = seccion
        self.__cursos_inscritos = cursos_inscritos   # str separado por comas

    # ── Getters ──────────────────────────────────────────────────────
    def get_matricula(self):          return self.__matricula
    def get_seccion(self):            return self.__seccion
    def get_cursos_inscritos(self):   return self.__cursos_inscritos

    # ── Setters ──────────────────────────────────────────────────────
    def set_matricula(self, matricula):    self.__matricula = matricula
    def set_seccion(self, seccion):        self.__seccion = seccion
    def set_cursos_inscritos(self, c):     self.__cursos_inscritos = c

    def agregarCurso(self, curso: str):
        """Agrega un curso a la lista de cursos inscritos."""
        self.__cursos_inscritos = (
            self.__cursos_inscritos + f", {curso}"
            if self.__cursos_inscritos else curso
        )

    # ── Polimorfismo ─────────────────────────────────────────────────
    def calcularCostoMatricula(self) -> float:
        """Costo base $50 + $5 por punto de promedio (incentivo académico)."""
        return round(50 + (self.get_promedio() * 5), 2)

    def generarReporte(self) -> str:
        return (
            f"REPORTE ESTUDIANTE\n"
            f"Nombre: {self.get_nombre_completo()}\n"
            f"Matrícula: {self.__matricula} | Sección: {self.__seccion}\n"
            f"Grado: {self.get_grado()} | Estado: {self.get_estado()}\n"
            f"Nota: {self.get_promedio()} | Cursos: {self.__cursos_inscritos}\n"
            f"Historial: {self.get_historial_academico()}"
        )

    def to_dict(self) -> dict:
        return {
            "tipo":               "Estudiante",
            "id":                 self.get_id_usuario(),
            "nombre":             self.get_nombre(),
            "apellido":           self.get_apellido(),
            "correo":             self.get_correo(),
            "estado":             self.get_estado(),
            "grado":              self.get_grado(),
            "historial_academico": self.get_historial_academico(),
            "promedio":           self.get_promedio(),
            "observacion":        self.get_observacion(),
            "matricula":          self.__matricula,
            "seccion":            self.__seccion,
            "extra":              self.__cursos_inscritos,
        }
