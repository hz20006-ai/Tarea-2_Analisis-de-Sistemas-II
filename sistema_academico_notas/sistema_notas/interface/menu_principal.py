import tkinter as tk
from tkinter import font as tkfont

COLOR_PRIMARIO    = "#1a3a5c"
COLOR_SECUNDARIO  = "#2980b9"
COLOR_ACENTO      = "#27ae60"
COLOR_NEUTRO      = "#7f8c8d"
COLOR_FONDO       = "#ecf0f1"
COLOR_TEXTO_CLARO = "#ffffff"
COLOR_TEXTO_OSCURO= "#2c3e50"


class MenuPrincipal:
   

    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Gestión Académica y Seguimiento Estudiantil")
        self.root.geometry("700x480")
        self.root.resizable(False, False)
        self.root.configure(bg=COLOR_FONDO)
        self._centrar_ventana(700, 480)
        self._construir_ui()

    # ── Utilidades ────────────────────────────────────────────────────
    def _centrar_ventana(self, ancho, alto):
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth()  - ancho) // 2
        y = (self.root.winfo_screenheight() - alto)  // 2
        self.root.geometry(f"{ancho}x{alto}+{x}+{y}")

    # ── UI ────────────────────────────────────────────────────────────
    def _construir_ui(self):
        # ── Encabezado ──────────────────────────────────────────────
        header = tk.Frame(self.root, bg=COLOR_PRIMARIO)
        header.pack(fill="x")

        tk.Label(
            header,
            text="🎓",
            bg=COLOR_PRIMARIO, fg=COLOR_TEXTO_CLARO,
            font=("Segoe UI", 36)
        ).pack(pady=(28, 4))

        tk.Label(
            header,
            text="Sistema de Gestión Académica",
            bg=COLOR_PRIMARIO, fg=COLOR_TEXTO_CLARO,
            font=("Segoe UI", 17, "bold")
        ).pack()

        tk.Label(
            header,
            text="y Seguimiento Estudiantil",
            bg=COLOR_PRIMARIO, fg="#a8c8e8",
            font=("Segoe UI", 12)
        ).pack(pady=(0, 22))

        # ── Subtítulo ────────────────────────────────────────────────
        tk.Label(
            self.root,
            text="Selecciona una opción para continuar",
            bg=COLOR_FONDO, fg=COLOR_TEXTO_OSCURO,
            font=("Segoe UI", 11)
        ).pack(pady=(28, 10))

        # ── Botones ──────────────────────────────────────────────────
        frame_botones = tk.Frame(self.root, bg=COLOR_FONDO)
        frame_botones.pack(pady=10)

        # Botón 1 — Inicio de sesión
        self._boton_tarjeta(
            frame_botones,
            icono="🔐",
            titulo="Inicio de sesión",
            descripcion="Accede con tu usuario y contraseña",
            color=COLOR_SECUNDARIO,
            comando=self._abrir_login,
            col=0
        )

        # Separador vertical
        tk.Frame(frame_botones, bg="#d0d7de", width=2, height=120).grid(
            row=0, column=1, padx=20, pady=10
        )

        # Botón 2 — Gestión académica
        self._boton_tarjeta(
            frame_botones,
            icono="📋",
            titulo="Gestión académica",
            descripcion="Administra estudiantes, cursos y reportes",
            color=COLOR_ACENTO,
            comando=self._abrir_gestion,
            col=2
        )

        # ── Pie de página ────────────────────────────────────────────
        tk.Label(
            self.root,
            text="© 2025  Sistema Académico  ·  Todos los derechos reservados",
            bg=COLOR_FONDO, fg=COLOR_NEUTRO,
            font=("Segoe UI", 8)
        ).pack(side="bottom", pady=10)

    def _boton_tarjeta(self, parent, icono, titulo, descripcion, color, comando, col):
        """Crea una tarjeta-botón con icono, título y descripción."""
        card = tk.Frame(parent, bg="white", relief="flat",
                        highlightbackground="#d0d7de", highlightthickness=1,
                        cursor="hand2")
        card.grid(row=0, column=col, padx=10, ipadx=10, ipady=10)

        tk.Label(card, text=icono, bg="white",
                 font=("Segoe UI", 30)).pack(pady=(16, 4))

        tk.Label(card, text=titulo, bg="white", fg=COLOR_TEXTO_OSCURO,
                 font=("Segoe UI", 12, "bold")).pack()

        tk.Label(card, text=descripcion, bg="white", fg=COLOR_NEUTRO,
                 font=("Segoe UI", 9), wraplength=170).pack(pady=(2, 14))

        btn = tk.Button(
            card, text=f"Abrir  →", command=comando,
            bg=color, fg=COLOR_TEXTO_CLARO,
            font=("Segoe UI", 10, "bold"),
            relief="flat", cursor="hand2",
            padx=20, pady=6
        )
        btn.pack(pady=(0, 16))

        # Hover effect
        def on_enter(e):
            card.config(highlightbackground=color)
        def on_leave(e):
            card.config(highlightbackground="#d0d7de")
        card.bind("<Enter>", on_enter)
        card.bind("<Leave>", on_leave)
        for w in card.winfo_children():
            w.bind("<Enter>", on_enter)
            w.bind("<Leave>", on_leave)

    # ── Navegación ────────────────────────────────────────────────────
    def _abrir_login(self):
        """Abre la ventana de Login con autenticación por roles."""
        from interface.login import Login
        ventana = tk.Toplevel(self.root)
        Login(ventana)

    def _abrir_gestion(self):
        """Abre la Interfaz_principal de gestión académica."""
        from interface.Interfaz_principal import Interfaz_principal
        ventana = tk.Toplevel(self.root)
        Interfaz_principal(ventana)

    @staticmethod
    def _aviso(msg):
        import tkinter.messagebox as mb
        mb.showwarning("Módulo no disponible", msg)
