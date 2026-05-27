import tkinter as tk
from tkinter import ttk
from Datos.datos_usuarios import cargar_datos

COLOR_PRIMARIO    = "#1a3a5c"
COLOR_SECUNDARIO  = "#2980b9"
COLOR_ACENTO      = "#27ae60"
COLOR_NEUTRO      = "#7f8c8d"
COLOR_FONDO       = "#ecf0f1"
COLOR_TEXTO_CLARO = "#ffffff"
COLOR_TEXTO_OSCURO= "#2c3e50"


class VistaEstudiante:
    """El Estudiante solo puede visualizar su propio récord académico. Sin CRUD."""

    def __init__(self, root, datos_user):
        self.root       = root
        self.datos_user = datos_user
        self.root.title(f"Mi récord — {datos_user['nombre']}")
        self.root.geometry("700x560")
        self.root.resizable(False, False)
        self.root.configure(bg=COLOR_FONDO)
        self._centrar(700, 560)

        datos_todos = cargar_datos()
        self.mi_record = next(
            (u for u in datos_todos if u["id"] == datos_user["id_referencia"]), None
        )
        self._construir_ui()

    def _centrar(self, w, h):
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth()  - w) // 2
        y = (self.root.winfo_screenheight() - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def _construir_ui(self):
        # Header
        header = tk.Frame(self.root, bg=COLOR_ACENTO)
        header.pack(fill="x")
        tk.Label(header, text=f"🎓  Mi Récord Académico",
                 bg=COLOR_ACENTO, fg=COLOR_TEXTO_CLARO,
                 font=("Segoe UI", 13, "bold"), pady=10).pack(side="left", padx=16)
        tk.Button(header, text="🚪 Salir", command=self.root.destroy,
                  bg="#1e8449", fg=COLOR_TEXTO_CLARO,
                  font=("Segoe UI", 8, "bold"), relief="flat",
                  cursor="hand2", padx=10, pady=4).pack(side="right", padx=10, pady=6)

        if not self.mi_record:
            tk.Label(self.root, text="⚠️  No se encontró tu registro.",
                     bg=COLOR_FONDO, fg="red",
                     font=("Segoe UI", 12)).pack(pady=40)
            return

        r = self.mi_record

        # Tarjeta de perfil
        card = tk.Frame(self.root, bg="white", relief="flat",
                        highlightbackground="#d0d7de", highlightthickness=1)
        card.pack(padx=30, pady=20, fill="x")

        tk.Label(card, text="👤", bg="white",
                 font=("Segoe UI", 40)).pack(pady=(18, 4))
        tk.Label(card, text=f"{r.get('nombre','')} {r.get('apellido','')}",
                 bg="white", fg=COLOR_TEXTO_OSCURO,
                 font=("Segoe UI", 16, "bold")).pack()
        tk.Label(card, text=f"Matrícula: {r.get('matricula','N/A')}",
                 bg="white", fg=COLOR_NEUTRO,
                 font=("Segoe UI", 10)).pack(pady=(2, 16))

        # Campos del record
        campos = tk.Frame(card, bg="white")
        campos.pack(padx=24, pady=(0, 18), fill="x")

        info = [
            ("📚 Grado / Nivel",     r.get("grado", "N/A")),
            ("📧 Correo",            r.get("correo", "N/A")),
            ("🔖 Estado",            r.get("estado", "N/A")),
            ("📖 Cursos / Materias", r.get("extra", "N/A")),
            ("📝 Observación",       r.get("observacion", "N/A")),
        ]
        for i, (label, valor) in enumerate(info):
            tk.Label(campos, text=label+":", bg="white", fg=COLOR_PRIMARIO,
                     font=("Segoe UI", 9, "bold"), anchor="w").grid(
                row=i, column=0, sticky="w", pady=4, padx=(0, 12))
            tk.Label(campos, text=valor, bg="white", fg=COLOR_TEXTO_OSCURO,
                     font=("Segoe UI", 9), anchor="w", wraplength=380).grid(
                row=i, column=1, sticky="w", pady=4)

        # Nota destacada
        nota_frame = tk.Frame(self.root, bg=COLOR_FONDO)
        nota_frame.pack(pady=6)

        nota = r.get("promedio", "N/A")
        try:
            nota_f = float(nota)
            color_nota = COLOR_ACENTO if nota_f >= 7 else ("#d35400" if nota_f >= 5 else "#c0392b")
        except:
            color_nota = COLOR_NEUTRO

        nota_card = tk.Frame(nota_frame, bg=color_nota,
                             highlightbackground=color_nota, highlightthickness=0)
        nota_card.pack(ipadx=30, ipady=10)
        tk.Label(nota_card, text="⭐  Nota", bg=color_nota, fg=COLOR_TEXTO_CLARO,
                 font=("Segoe UI", 10)).pack()
        tk.Label(nota_card, text=str(nota), bg=color_nota, fg=COLOR_TEXTO_CLARO,
                 font=("Segoe UI", 28, "bold")).pack()
        tk.Label(nota_card, text="escala 0 – 10", bg=color_nota, fg=COLOR_TEXTO_CLARO,
                 font=("Segoe UI", 8)).pack()

        # Historial
        hist_frame = tk.LabelFrame(self.root, text=" 📋 Historial Académico ",
                                   bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                                   font=("Segoe UI", 9, "bold"), padx=12, pady=8)
        hist_frame.pack(fill="x", padx=30, pady=(10, 16))
        tk.Label(hist_frame, text=r.get("historial_academico", "Sin historial registrado."),
                 bg=COLOR_FONDO, fg=COLOR_TEXTO_OSCURO,
                 font=("Segoe UI", 9), wraplength=580, justify="left").pack(anchor="w")

        tk.Label(self.root,
                 text="⚠️  Vista de solo lectura. Contacta a tu docente o administrador para modificaciones.",
                 bg=COLOR_FONDO, fg=COLOR_NEUTRO,
                 font=("Segoe UI", 8)).pack(side="bottom", pady=8)
