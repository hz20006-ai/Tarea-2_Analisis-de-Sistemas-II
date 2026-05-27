import tkinter as tk
from interface.Interfaz_principal import Interfaz_principal

COLOR_PRIMARIO    = "#1a3a5c"
COLOR_PELIGRO     = "#c0392b"
COLOR_TEXTO_CLARO = "#ffffff"


class VistaAdmin:
    """El Administrador tiene acceso total más gestión de credenciales."""

    def __init__(self, root, datos_user):
        self.root      = root
        self.datos_user = datos_user
        self.root.title(f"Administrador — {datos_user['nombre']}")

        # Banner
        banner = tk.Frame(self.root, bg=COLOR_PELIGRO)
        banner.pack(fill="x")
        tk.Label(
            banner,
            text=f"🔑  Administrador: {datos_user['nombre']}    |    Acceso total al sistema",
            bg=COLOR_PELIGRO, fg=COLOR_TEXTO_CLARO,
            font=("Segoe UI", 9, "bold"), pady=5
        ).pack(side="left", padx=12)

        # Botón gestión de usuarios del sistema
        tk.Button(
            banner, text="🔐 Gestionar usuarios",
            command=self._abrir_gestion_usuarios,
            bg="#922b21", fg=COLOR_TEXTO_CLARO,
            font=("Segoe UI", 8, "bold"), relief="flat",
            cursor="hand2", padx=10, pady=3
        ).pack(side="right", padx=4, pady=5)

        tk.Button(
            banner, text="📅 Asistencia",
            command=self._abrir_asistencia,
            bg="#1a5276", fg=COLOR_TEXTO_CLARO,
            font=("Segoe UI", 8, "bold"), relief="flat",
            cursor="hand2", padx=10, pady=3
        ).pack(side="right", padx=4, pady=5)

        tk.Button(
            banner, text="📝 Calificaciones",
            command=self._abrir_calificaciones,
            bg="#1e8449", fg=COLOR_TEXTO_CLARO,
            font=("Segoe UI", 8, "bold"), relief="flat",
            cursor="hand2", padx=10, pady=3
        ).pack(side="right", padx=4, pady=5)

        tk.Button(
            banner, text="🚪 Cerrar sesión",
            command=self.root.destroy,
            bg="#7b241c", fg=COLOR_TEXTO_CLARO,
            font=("Segoe UI", 8, "bold"), relief="flat",
            cursor="hand2", padx=10, pady=3
        ).pack(side="right", padx=4, pady=5)

        Interfaz_principal(self.root)

    def _abrir_asistencia(self):
        from interface.vista_asistencia import VistaAsistencia
        VistaAsistencia(self.root, self.datos_user)

    def _abrir_calificaciones(self):
        from interface.vista_calificaciones import VistaCalificaciones
        VistaCalificaciones(self.root, self.datos_user)

    def _abrir_gestion_usuarios(self):
        from interface.gestion_usuarios_sistema import GestionUsuariosSistema
        GestionUsuariosSistema(self.root)
