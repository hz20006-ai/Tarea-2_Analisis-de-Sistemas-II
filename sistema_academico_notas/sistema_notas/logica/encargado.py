from logica.usuario import Usuario


class Encargado(Usuario):
    """
    Subclase de Usuario que representa a un Encargado/Tutor de un estudiante.
    Tiene acceso de solo lectura al récord del estudiante a su cargo.
    """

    def __init__(self, *args, parentesco, telefono_contacto, id_estudiante_cargo):
        super().__init__(*args)
        self.__parentesco           = parentesco          # "Padre" | "Madre" | "Tutor"
        self.__telefono_contacto    = telefono_contacto
        self.__id_estudiante_cargo  = id_estudiante_cargo  # FK al id del estudiante

    # ── Getters ──────────────────────────────────────────────────────
    def get_parentesco(self):           return self.__parentesco
    def get_telefono_contacto(self):    return self.__telefono_contacto
    def get_id_estudiante_cargo(self):  return self.__id_estudiante_cargo

    # ── Setters ──────────────────────────────────────────────────────
    def set_parentesco(self, p):            self.__parentesco = p
    def set_telefono_contacto(self, t):     self.__telefono_contacto = t
    def set_id_estudiante_cargo(self, i):   self.__id_estudiante_cargo = i

    def generarReporteEstudiante(self):
        """Genera un resumen del estudiante a cargo para el encargado."""
        return f"Reporte generado para estudiante ID {self.__id_estudiante_cargo}."

    # ── Polimorfismo ─────────────────────────────────────────────────
    def calcularCostoMatricula(self):
        """Los encargados no tienen costo de matrícula propio."""
        return 0.0

    def to_dict(self):
        return {
            "tipo":               "Encargado",
            "id":                 self.get_id_usuario(),
            "nombre":             self.get_nombre(),
            "apellido":           self.get_apellido(),
            "correo":             self.get_correo(),
            "estado":             self.get_estado(),
            "grado":              self.get_grado(),
            "historial_academico": self.get_historial_academico(),
            "promedio":           self.get_promedio(),
            "observacion":        self.get_observacion(),
            "matricula":          self.__parentesco,
            "extra":              str(self.__id_estudiante_cargo),
        }
