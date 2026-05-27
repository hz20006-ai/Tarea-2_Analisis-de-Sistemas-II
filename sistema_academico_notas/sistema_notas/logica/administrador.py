from logica.usuario import Usuario


class Administrador(Usuario):
    """
    Subclase de Usuario que representa a un Administrador del sistema.
    Gestiona nivel de acceso, departamento y permisos del sistema.
    """

    NIVELES_VALIDOS = ["1-Básico", "2-Medio", "3-Total"]

    def __init__(self, *args, nivel_acceso, departamento, permisos):
        super().__init__(*args)
        self.__nivel_acceso = nivel_acceso   # "1-Básico" | "2-Medio" | "3-Total"
        self.__departamento = departamento
        self.__permisos     = permisos       # descripción de permisos

    # ── Getters ──────────────────────────────────────────────────────
    def get_nivel_acceso(self):  return self.__nivel_acceso
    def get_departamento(self):  return self.__departamento
    def get_permisos(self):      return self.__permisos

    # ── Setters ──────────────────────────────────────────────────────
    def set_nivel_acceso(self, n):  self.__nivel_acceso = n
    def set_departamento(self, d):  self.__departamento = d
    def set_permisos(self, p):      self.__permisos = p

    def registrarAccionSistema(self) -> str:
        return "Acción administrativa registrada en bitácora."

    # ── Polimorfismo ─────────────────────────────────────────────────
    def calcularCostoMatricula(self) -> float:
        """Presupuesto administrativo según nivel de acceso."""
        niveles = {"1": 500, "2": 800, "3": 1200}
        nivel_key = str(self.__nivel_acceso).split("-")[0].strip()
        base = niveles.get(nivel_key, 500)
        return round(base + (self.get_promedio() * 15), 2)

    def generarReporte(self) -> str:
        return (
            f"REPORTE ADMINISTRADOR\n"
            f"Nombre: {self.get_nombre_completo()}\n"
            f"Nivel acceso: {self.__nivel_acceso} | Departamento: {self.__departamento}\n"
            f"Permisos: {self.__permisos}\n"
            f"Estado: {self.get_estado()}"
        )

    def to_dict(self) -> dict:
        return {
            "tipo":               "Administrador",
            "id":                 self.get_id_usuario(),
            "nombre":             self.get_nombre(),
            "apellido":           self.get_apellido(),
            "correo":             self.get_correo(),
            "estado":             self.get_estado(),
            "grado":              self.get_grado(),
            "historial_academico": self.get_historial_academico(),
            "promedio":           self.get_promedio(),
            "observacion":        self.get_observacion(),
            "matricula":          self.__nivel_acceso,
            "extra":              self.__departamento,
        }
