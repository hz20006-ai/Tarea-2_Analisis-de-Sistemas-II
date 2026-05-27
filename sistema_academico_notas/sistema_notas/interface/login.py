import tkinter as tk
from tkinter import messagebox
from Datos.database import get_db

COLOR_PRIMARIO    = "#1a3a5c"
COLOR_SECUNDARIO  = "#2980b9"
COLOR_ACENTO      = "#27ae60"
COLOR_PELIGRO     = "#c0392b"
COLOR_NEUTRO      = "#7f8c8d"
COLOR_FONDO       = "#ecf0f1"
COLOR_TEXTO_CLARO = "#ffffff"
COLOR_TEXTO_OSCURO= "#2c3e50"

class Login:
    def __init__(self, root):
        self.root = root
        self.root.title("Inicio de sesión — Sistema Académico")
        self.root.geometry("420x500")
        self.root.resizable(False, False)
        self.root.configure(bg=COLOR_FONDO)
        self._centrar(420, 500)
        self._construir_ui()

    def _centrar(self, w, h):
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth()  - w) // 2
        y = (self.root.winfo_screenheight() - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def _construir_ui(self):
        # Header
        header = tk.Frame(self.root, bg=COLOR_PRIMARIO)
        header.pack(fill="x")
        tk.Label(header, text="🎓", bg=COLOR_PRIMARIO, fg=COLOR_TEXTO_CLARO,
                 font=("Segoe UI", 32)).pack(pady=(24, 4))
        tk.Label(header, text="Iniciar sesión", bg=COLOR_PRIMARIO,
                 fg=COLOR_TEXTO_CLARO, font=("Segoe UI", 15, "bold")).pack()
        tk.Label(header, text="Sistema de Gestión Académica", bg=COLOR_PRIMARIO,
                 fg="#a8c8e8", font=("Segoe UI", 9)).pack(pady=(2, 20))

        # Card formulario
        card = tk.Frame(self.root, bg="white", relief="flat",
                        highlightbackground="#d0d7de", highlightthickness=1)
        card.pack(padx=36, pady=24, fill="x")

        # Roles info
        tk.Label(card, text="Roles disponibles", bg="white", fg=COLOR_NEUTRO,
                 font=("Segoe UI", 8, "bold")).pack(pady=(14, 2))
        roles_frame = tk.Frame(card, bg="white")
        roles_frame.pack()
        for rol, color in [("Administrador","#1a3a5c"),("Docente","#2980b9"),
                            ("Estudiante","#27ae60"),("Encargado","#d35400")]:
            tk.Label(roles_frame, text=f"● {rol}", bg="white", fg=color,
                     font=("Segoe UI", 8)).pack(side="left", padx=6)

        tk.Frame(card, bg="#e8ecef", height=1).pack(fill="x", padx=16, pady=10)

        # Campos
        for label, attr, show in [("Usuario", "entry_user", ""),
                                   ("Contraseña", "entry_pass", "●")]:
            tk.Label(card, text=label, bg="white", fg=COLOR_TEXTO_OSCURO,
                     font=("Segoe UI", 9, "bold"), anchor="w").pack(
                fill="x", padx=20, pady=(6, 1))
            e = tk.Entry(card, show=show, font=("Segoe UI", 11),
                         relief="solid", bd=1, bg="#f8f9fa")
            e.pack(fill="x", padx=20, ipady=6)
            setattr(self, attr, e)

        # Mostrar/ocultar contraseña
        self._mostrar_pass = tk.BooleanVar(value=False)
        tk.Checkbutton(card, text="Mostrar contraseña",
                       variable=self._mostrar_pass,
                       command=self._toggle_pass,
                       bg="white", fg=COLOR_NEUTRO,
                       font=("Segoe UI", 8), cursor="hand2").pack(
            anchor="w", padx=20, pady=(4, 0))

        # Botón ingresar
        tk.Button(card, text="Ingresar  →", command=self._autenticar,
                  bg=COLOR_SECUNDARIO, fg=COLOR_TEXTO_CLARO,
                  font=("Segoe UI", 11, "bold"), relief="flat",
                  cursor="hand2", pady=8).pack(
            fill="x", padx=20, pady=(14, 20))

        self.entry_user.bind("<Return>", lambda e: self.entry_pass.focus())
        self.entry_pass.bind("<Return>", lambda e: self._autenticar())
        self.entry_user.focus()

        # Pie
        tk.Label(self.root, text="© 2025  Sistema Académico",
                 bg=COLOR_FONDO, fg=COLOR_NEUTRO,
                 font=("Segoe UI", 8)).pack(side="bottom", pady=8)

    def _toggle_pass(self):
        self.entry_pass.config(show="" if self._mostrar_pass.get() else "●")

    def _autenticar(self):
        usuario  = self.entry_user.get().strip()
        password = self.entry_pass.get().strip()
        if not usuario or not password:
            messagebox.showwarning("Campos vacíos", "Ingresa usuario y contraseña.", parent=self.root)
            return
        db = get_db()
        datos_user = db.autenticar(usuario, password)
        if not datos_user:
            messagebox.showerror("Acceso denegado",
                                 "Usuario o contraseña incorrectos.", parent=self.root)
            return

        self.root.withdraw()
        self._abrir_vista(datos_user)

    def _abrir_vista(self, datos_user):
        rol = datos_user["rol"]
        ventana = tk.Toplevel()
        ventana.protocol("WM_DELETE_WINDOW", lambda: self._cerrar(ventana))

        if rol == "Administrador":
            from interface.vista_admin import VistaAdmin
            VistaAdmin(ventana, datos_user)
        elif rol == "Docente":
            from interface.vista_docente import VistaDocente
            VistaDocente(ventana, datos_user)
        elif rol == "Estudiante":
            from interface.vista_estudiante import VistaEstudiante
            VistaEstudiante(ventana, datos_user)
        elif rol == "Encargado":
            from interface.vista_encargado import VistaEncargado
            VistaEncargado(ventana, datos_user)

    def _cerrar(self, ventana):
        ventana.destroy()
        self.root.deiconify()
