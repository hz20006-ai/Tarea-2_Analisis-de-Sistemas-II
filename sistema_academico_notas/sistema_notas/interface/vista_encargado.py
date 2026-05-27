import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from Datos.datos_usuarios import cargar_datos
import os, json

COLOR_PRIMARIO    = "#1a3a5c"
COLOR_SECUNDARIO  = "#2980b9"
COLOR_ACENTO      = "#27ae60"
COLOR_ADVERTENCIA = "#d35400"
COLOR_NEUTRO      = "#7f8c8d"
COLOR_FONDO       = "#ecf0f1"
COLOR_TEXTO_CLARO = "#ffffff"
COLOR_TEXTO_OSCURO= "#2c3e50"


class VistaEncargado:
    """
    El Encargado puede:
      - Ver el récord académico del estudiante a su cargo.
      - Generar un reporte detallado del estudiante.
    Sin acceso al CRUD ni a otros registros.
    """

    def __init__(self, root, datos_user):
        self.root        = root
        self.datos_user  = datos_user
        self.est_id      = datos_user.get("estudiante_id")
        self.est_nombre  = datos_user.get("estudiante_nombre", "Estudiante")

        self.root.title(f"Encargado — {datos_user['nombre']}")
        self.root.geometry("760x620")
        self.root.resizable(False, False)
        self.root.configure(bg=COLOR_FONDO)
        self._centrar(760, 620)

        datos_todos = cargar_datos()
        self.estudiante = next(
            (u for u in datos_todos if u["id"] == self.est_id), None
        )
        self._construir_ui()

    def _centrar(self, w, h):
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth()  - w) // 2
        y = (self.root.winfo_screenheight() - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def _construir_ui(self):
        # Header
        header = tk.Frame(self.root, bg=COLOR_ADVERTENCIA)
        header.pack(fill="x")
        tk.Label(header,
                 text=f"👨‍👩‍👧  Encargado: {self.datos_user['nombre']}    |    Estudiante: {self.est_nombre}",
                 bg=COLOR_ADVERTENCIA, fg=COLOR_TEXTO_CLARO,
                 font=("Segoe UI", 9, "bold"), pady=6).pack(side="left", padx=14)
        tk.Button(header, text="🚪 Salir", command=self.root.destroy,
                  bg="#a04000", fg=COLOR_TEXTO_CLARO,
                  font=("Segoe UI", 8, "bold"), relief="flat",
                  cursor="hand2", padx=10, pady=3).pack(side="right", padx=10, pady=5)

        # Título
        tk.Label(self.root, text="📋  Récord Académico del Estudiante a su Cargo",
                 bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                 font=("Segoe UI", 12, "bold")).pack(pady=(16, 4))

        if not self.estudiante:
            tk.Label(self.root, text="⚠️  No se encontró el registro del estudiante.",
                     bg=COLOR_FONDO, fg="red", font=("Segoe UI", 11)).pack(pady=40)
            return

        r = self.estudiante

        # Tarjeta perfil
        card = tk.Frame(self.root, bg="white", relief="flat",
                        highlightbackground="#d0d7de", highlightthickness=1)
        card.pack(padx=30, pady=8, fill="x")

        top_card = tk.Frame(card, bg="white")
        top_card.pack(fill="x", padx=20, pady=14)

        tk.Label(top_card, text="🎓", bg="white",
                 font=("Segoe UI", 34)).pack(side="left", padx=(0, 14))

        info_frame = tk.Frame(top_card, bg="white")
        info_frame.pack(side="left", fill="x", expand=True)

        tk.Label(info_frame,
                 text=f"{r.get('nombre','')} {r.get('apellido','')}",
                 bg="white", fg=COLOR_TEXTO_OSCURO,
                 font=("Segoe UI", 15, "bold")).pack(anchor="w")
        tk.Label(info_frame,
                 text=f"Matrícula: {r.get('matricula','N/A')}   ·   Grado: {r.get('grado','N/A')}",
                 bg="white", fg=COLOR_NEUTRO,
                 font=("Segoe UI", 9)).pack(anchor="w", pady=2)

        # Estado con badge
        estado = r.get("estado","N/A")
        col_estado = {"activo": COLOR_ACENTO, "inactivo": COLOR_NEUTRO,
                      "egresado": COLOR_SECUNDARIO, "suspendido": "#c0392b"}.get(estado, COLOR_NEUTRO)
        tk.Label(info_frame, text=f"  {estado.upper()}  ",
                 bg=col_estado, fg="white",
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")

        # Nota destacada (lado derecho de la tarjeta)
        nota = r.get("promedio", "N/A")
        try:
            nota_f   = float(nota)
            col_nota = COLOR_ACENTO if nota_f >= 7 else ("#d35400" if nota_f >= 5 else "#c0392b")
        except:
            col_nota = COLOR_NEUTRO

        nota_box = tk.Frame(top_card, bg=col_nota)
        nota_box.pack(side="right", ipadx=18, ipady=10)
        tk.Label(nota_box, text="Nota", bg=col_nota, fg="white",
                 font=("Segoe UI", 9)).pack()
        tk.Label(nota_box, text=str(nota), bg=col_nota, fg="white",
                 font=("Segoe UI", 26, "bold")).pack()
        tk.Label(nota_box, text="/ 10", bg=col_nota, fg="white",
                 font=("Segoe UI", 8)).pack()

        # Separador
        tk.Frame(card, bg="#e8ecef", height=1).pack(fill="x", padx=16)

        # Campos secundarios
        campos_frame = tk.Frame(card, bg="white")
        campos_frame.pack(fill="x", padx=20, pady=12)

        datos_extra = [
            ("📧 Correo",            r.get("correo","N/A")),
            ("📖 Cursos / Materias", r.get("extra","N/A")),
            ("📝 Observación",       r.get("observacion","N/A")),
        ]
        for i, (lbl, val) in enumerate(datos_extra):
            tk.Label(campos_frame, text=lbl+":", bg="white", fg=COLOR_PRIMARIO,
                     font=("Segoe UI", 9, "bold"), anchor="w").grid(
                row=i, column=0, sticky="w", pady=3, padx=(0,12))
            tk.Label(campos_frame, text=val, bg="white", fg=COLOR_TEXTO_OSCURO,
                     font=("Segoe UI", 9), anchor="w", wraplength=440).grid(
                row=i, column=1, sticky="w", pady=3)

        # Historial
        hist = tk.LabelFrame(self.root, text=" 📋 Historial Académico ",
                             bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                             font=("Segoe UI", 9, "bold"), padx=12, pady=8)
        hist.pack(fill="x", padx=30, pady=(8, 6))
        tk.Label(hist,
                 text=r.get("historial_academico", "Sin historial registrado."),
                 bg=COLOR_FONDO, fg=COLOR_TEXTO_OSCURO,
                 font=("Segoe UI", 9), wraplength=640, justify="left").pack(anchor="w")

        # Botones
        btn_frame = tk.Frame(self.root, bg=COLOR_FONDO)
        btn_frame.pack(pady=12)

        tk.Button(btn_frame, text="📊  Generar Reporte del Estudiante",
                  command=self._generar_reporte,
                  bg=COLOR_ADVERTENCIA, fg=COLOR_TEXTO_CLARO,
                  font=("Segoe UI", 10, "bold"),
                  relief="flat", cursor="hand2",
                  padx=18, pady=8).pack(side="left", padx=8)

        tk.Button(btn_frame, text="🔄  Actualizar vista",
                  command=self._recargar,
                  bg=COLOR_SECUNDARIO, fg=COLOR_TEXTO_CLARO,
                  font=("Segoe UI", 10, "bold"),
                  relief="flat", cursor="hand2",
                  padx=18, pady=8).pack(side="left", padx=8)

        tk.Label(self.root,
                 text="⚠️  Vista de solo lectura. Para modificaciones contacta al docente o administrador.",
                 bg=COLOR_FONDO, fg=COLOR_NEUTRO,
                 font=("Segoe UI", 8)).pack(side="bottom", pady=8)

    # ── Reporte ───────────────────────────────────────────────────────
    def _generar_reporte(self):
        r = self.estudiante
        if not r:
            return

        ventana = tk.Toplevel(self.root)
        ventana.title(f"📊 Reporte — {r.get('nombre','')} {r.get('apellido','')}")
        ventana.geometry("660x560")
        ventana.configure(bg=COLOR_FONDO)
        ventana.grab_set()

        # Encabezado reporte
        tk.Label(ventana,
                 text=f"📊  Reporte Académico del Estudiante",
                 bg=COLOR_PRIMARIO, fg=COLOR_TEXTO_CLARO,
                 font=("Segoe UI", 13, "bold"), pady=12).pack(fill="x")

        tk.Label(ventana,
                 text=f"Generado por: {self.datos_user['nombre']} (Encargado)",
                 bg=COLOR_FONDO, fg=COLOR_NEUTRO,
                 font=("Segoe UI", 8, "italic")).pack(pady=(6, 0))

        # Datos del estudiante
        fs = tk.LabelFrame(ventana, text=" 🎓 Datos del Estudiante ",
                           bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                           font=("Segoe UI", 10, "bold"), padx=14, pady=10)
        fs.pack(fill="x", padx=20, pady=(10, 6))

        campos = [
            ("Nombre completo", f"{r.get('nombre','')} {r.get('apellido','')}"),
            ("Matrícula",       r.get("matricula","N/A")),
            ("Grado / Nivel",   r.get("grado","N/A")),
            ("Correo",          r.get("correo","N/A")),
            ("Estado",          r.get("estado","N/A")),
            ("Cursos / Materias", r.get("extra","N/A")),
        ]
        for i, (lbl, val) in enumerate(campos):
            tk.Label(fs, text=lbl+":", bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                     font=("Segoe UI", 9, "bold")).grid(
                row=i//2, column=(i%2)*2, sticky="e", padx=(0,6), pady=4)
            tk.Label(fs, text=val, bg=COLOR_FONDO, fg=COLOR_TEXTO_OSCURO,
                     font=("Segoe UI", 9)).grid(
                row=i//2, column=(i%2)*2+1, sticky="w", pady=4)

        # Nota
        nota = r.get("promedio", "N/A")
        try:
            nota_f   = float(nota)
            col_nota = COLOR_ACENTO if nota_f >= 7 else ("#d35400" if nota_f >= 5 else "#c0392b")
            estado_nota = "✅ Aprobado" if nota_f >= 6 else "❌ Reprobado"
        except:
            col_nota = COLOR_NEUTRO
            estado_nota = "N/A"

        fn = tk.LabelFrame(ventana, text=" ⭐ Nota Académica ",
                           bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                           font=("Segoe UI", 10, "bold"), padx=14, pady=10)
        fn.pack(fill="x", padx=20, pady=4)

        nota_row = tk.Frame(fn, bg=COLOR_FONDO)
        nota_row.pack()
        nota_box = tk.Frame(nota_row, bg=col_nota)
        nota_box.pack(side="left", ipadx=20, ipady=8, padx=(0,20))
        tk.Label(nota_box, text=str(nota), bg=col_nota, fg="white",
                 font=("Segoe UI", 28, "bold")).pack()
        tk.Label(nota_box, text="/ 10", bg=col_nota, fg="white",
                 font=("Segoe UI", 9)).pack()
        tk.Label(nota_row, text=estado_nota, bg=COLOR_FONDO, fg=col_nota,
                 font=("Segoe UI", 14, "bold")).pack(side="left")

        # Historial
        fh = tk.LabelFrame(ventana, text=" 📋 Historial Académico ",
                           bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                           font=("Segoe UI", 10, "bold"), padx=14, pady=8)
        fh.pack(fill="x", padx=20, pady=4)
        tk.Label(fh, text=r.get("historial_academico","Sin historial."),
                 bg=COLOR_FONDO, fg=COLOR_TEXTO_OSCURO,
                 font=("Segoe UI", 9), wraplength=560, justify="left").pack(anchor="w")

        # Observaciones
        fo = tk.LabelFrame(ventana, text=" 📝 Observaciones ",
                           bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                           font=("Segoe UI", 10, "bold"), padx=14, pady=8)
        fo.pack(fill="x", padx=20, pady=4)
        tk.Label(fo, text=r.get("observacion","Sin observaciones."),
                 bg=COLOR_FONDO, fg=COLOR_TEXTO_OSCURO,
                 font=("Segoe UI", 9), wraplength=560, justify="left").pack(anchor="w")

        tk.Button(ventana, text="✖  Cerrar", command=ventana.destroy,
                  bg=COLOR_NEUTRO, fg=COLOR_TEXTO_CLARO,
                  font=("Segoe UI", 9, "bold"), width=12,
                  relief="flat", cursor="hand2").pack(pady=(6, 14))

    def _recargar(self):
        self.root.destroy()
        nueva = tk.Toplevel()
        VistaEncargado(nueva, self.datos_user)
