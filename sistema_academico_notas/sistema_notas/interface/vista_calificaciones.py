"""
vista_calificaciones.py
=======================
Módulo de registro y consulta de calificaciones por materia.
Accesible desde VistaDocente y VistaAdmin.
Permite ingresar notas por estudiante y materia, y generar reportes.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from Datos.database import get_db

COLOR_PRIMARIO    = "#1a3a5c"
COLOR_SECUNDARIO  = "#2980b9"
COLOR_ACENTO      = "#27ae60"
COLOR_PELIGRO     = "#c0392b"
COLOR_ADVERTENCIA = "#d35400"
COLOR_NEUTRO      = "#7f8c8d"
COLOR_FONDO       = "#ecf0f1"
COLOR_TEXTO_CLARO = "#ffffff"
COLOR_TEXTO_OSCURO= "#2c3e50"

PERIODOS = ["I Trimestre", "II Trimestre", "III Trimestre", "Final"]


class VistaCalificaciones:
    """
    Interfaz para registrar y consultar calificaciones de estudiantes.
    """

    def __init__(self, parent, datos_user=None):
        self.db         = get_db()
        self.datos_user = datos_user or {}

        self.win = tk.Toplevel(parent)
        self.win.title("📝  Registro de Calificaciones")
        self.win.geometry("960x640")
        self.win.configure(bg=COLOR_FONDO)
        self.win.grab_set()
        self._centrar(960, 640)
        self._asegurar_tabla_calificaciones()
        self._construir_ui()
        self._cargar_estudiantes()

    def _centrar(self, w, h):
        self.win.update_idletasks()
        x = (self.win.winfo_screenwidth()  - w) // 2
        y = (self.win.winfo_screenheight() - h) // 2
        self.win.geometry(f"{w}x{h}+{x}+{y}")

    def _asegurar_tabla_calificaciones(self):
        """Crea la tabla de calificaciones si no existe."""
        self.db.conn.execute("""
            CREATE TABLE IF NOT EXISTS calificaciones (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                estudiante_id   INTEGER NOT NULL,
                materia         TEXT    NOT NULL,
                periodo         TEXT    NOT NULL,
                nota            REAL    NOT NULL CHECK(nota >= 0 AND nota <= 10),
                observacion     TEXT    DEFAULT '',
                registrado_por  TEXT    DEFAULT '',
                fecha_registro  TEXT    DEFAULT (datetime('now','localtime')),
                UNIQUE(estudiante_id, materia, periodo)
            )
        """)
        self.db.conn.commit()

    def _construir_ui(self):
        # Header
        tk.Label(self.win,
                 text="📝  Registro de Calificaciones",
                 bg=COLOR_PRIMARIO, fg=COLOR_TEXTO_CLARO,
                 font=("Segoe UI", 13, "bold"), pady=12).pack(fill="x")

        # Formulario de ingreso
        form = tk.LabelFrame(self.win, text=" ➕ Registrar / Actualizar Calificación ",
                             bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                             font=("Segoe UI", 10, "bold"), padx=14, pady=8)
        form.pack(fill="x", padx=14, pady=(8, 4))

        # Fila 1
        tk.Label(form, text="Estudiante:", bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                 font=("Segoe UI", 9, "bold")).grid(row=0, column=0, sticky="e", padx=(0,4), pady=4)
        self.cb_estudiante = ttk.Combobox(form, width=28, state="readonly")
        self.cb_estudiante.grid(row=0, column=1, padx=(0,12), pady=4)

        tk.Label(form, text="Materia:", bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                 font=("Segoe UI", 9, "bold")).grid(row=0, column=2, sticky="e", padx=(0,4), pady=4)
        self.entry_materia = tk.Entry(form, width=22, relief="solid", bd=1)
        self.entry_materia.grid(row=0, column=3, padx=(0,12), pady=4)

        # Fila 2
        tk.Label(form, text="Período:", bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                 font=("Segoe UI", 9, "bold")).grid(row=1, column=0, sticky="e", padx=(0,4), pady=4)
        self.cb_periodo = ttk.Combobox(form, values=PERIODOS, width=28, state="readonly")
        self.cb_periodo.grid(row=1, column=1, padx=(0,12), pady=4)
        self.cb_periodo.set("I Trimestre")

        tk.Label(form, text="Nota (0-10):", bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                 font=("Segoe UI", 9, "bold")).grid(row=1, column=2, sticky="e", padx=(0,4), pady=4)
        self.entry_nota = tk.Entry(form, width=10, relief="solid", bd=1)
        self.entry_nota.grid(row=1, column=3, padx=(0,12), pady=4, sticky="w")

        tk.Label(form, text="Observación:", bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                 font=("Segoe UI", 9, "bold")).grid(row=2, column=0, sticky="e", padx=(0,4), pady=4)
        self.entry_obs_cal = tk.Entry(form, width=60, relief="solid", bd=1)
        self.entry_obs_cal.grid(row=2, column=1, columnspan=3, padx=(0,12), pady=4, sticky="ew")

        # Botones del formulario
        btn_row = tk.Frame(form, bg=COLOR_FONDO)
        btn_row.grid(row=3, column=0, columnspan=4, pady=(6, 2))
        for txt, cmd, col in [
            ("💾  Guardar", self._guardar_calificacion, COLOR_ACENTO),
            ("🔍  Ver historial del estudiante", self._ver_historial, COLOR_SECUNDARIO),
            ("📊  Reporte general", self._reporte_general, COLOR_ADVERTENCIA),
            ("🗑️  Eliminar selección", self._eliminar_calificacion, COLOR_PELIGRO),
        ]:
            tk.Button(btn_row, text=txt, command=cmd,
                      bg=col, fg=COLOR_TEXTO_CLARO,
                      font=("Segoe UI", 9, "bold"), relief="flat",
                      cursor="hand2", padx=10, pady=4).pack(side="left", padx=4)

        # Tabla de calificaciones
        frame_tabla = tk.LabelFrame(self.win, text=" 📋 Calificaciones Registradas ",
                                    bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                                    font=("Segoe UI", 10, "bold"), padx=8, pady=6)
        frame_tabla.pack(fill="both", expand=True, padx=14, pady=(4, 8))

        cols = ("ID", "Estudiante", "Materia", "Período", "Nota", "Estado", "Observación")
        self.tabla = ttk.Treeview(frame_tabla, columns=cols, show="headings", height=12)
        anchos = [50, 160, 140, 120, 70, 90, 200]
        for col, ancho in zip(cols, anchos):
            self.tabla.heading(col, text=col)
            self.tabla.column(col, width=ancho, anchor="center")
        sb_v = ttk.Scrollbar(frame_tabla, orient="vertical",   command=self.tabla.yview)
        sb_h = ttk.Scrollbar(frame_tabla, orient="horizontal", command=self.tabla.xview)
        self.tabla.configure(yscrollcommand=sb_v.set, xscrollcommand=sb_h.set)
        self.tabla.grid(row=0, column=0, sticky="nsew")
        sb_v.grid(row=0, column=1, sticky="ns")
        sb_h.grid(row=1, column=0, sticky="ew")
        frame_tabla.grid_rowconfigure(0, weight=1)
        frame_tabla.grid_columnconfigure(0, weight=1)
        self.tabla.bind("<<TreeviewSelect>>", self._seleccionar_fila)

        self.var_status = tk.StringVar(value="Listo.")
        tk.Label(self.win, textvariable=self.var_status,
                 bg=COLOR_PRIMARIO, fg=COLOR_TEXTO_CLARO,
                 font=("Segoe UI", 9), anchor="w", padx=10).pack(fill="x", side="bottom")

    def _cargar_estudiantes(self):
        """Carga la lista de estudiantes para el combobox."""
        filas = self.db.conn.execute(
            "SELECT id, nombre, apellido FROM usuarios_academicos "
            "WHERE tipo='Estudiante' ORDER BY apellido, nombre"
        ).fetchall()
        self._estudiantes_map = {f"{f['nombre']} {f['apellido']}": f["id"] for f in filas}
        self.cb_estudiante["values"] = list(self._estudiantes_map.keys())
        self._cargar_tabla_general()

    def _cargar_tabla_general(self):
        """Carga todas las calificaciones en la tabla."""
        for item in self.tabla.get_children():
            self.tabla.delete(item)
        filas = self.db.conn.execute("""
            SELECT c.id, ua.nombre||' '||ua.apellido as estudiante,
                   c.materia, c.periodo, c.nota, c.observacion
            FROM calificaciones c
            JOIN usuarios_academicos ua ON ua.id = c.estudiante_id
            ORDER BY ua.apellido, ua.nombre, c.materia, c.periodo
        """).fetchall()
        for f in filas:
            nota = f["nota"]
            estado = "✅ Aprobado" if nota >= 6 else "❌ Reprobado"
            self.tabla.insert("", "end", iid=str(f["id"]), values=(
                f["id"], f["estudiante"], f["materia"],
                f["periodo"], nota, estado, f["observacion"] or ""
            ))
        self.var_status.set(f"Total calificaciones: {len(filas)}")

    def _seleccionar_fila(self, event):
        sel = self.tabla.selection()
        if not sel:
            return
        values = self.tabla.item(sel[0], "values")
        # Llenar formulario con datos de la fila
        estudiante_nombre = values[1]
        if estudiante_nombre in (self.cb_estudiante["values"] or []):
            self.cb_estudiante.set(estudiante_nombre)
        self.entry_materia.delete(0, tk.END)
        self.entry_materia.insert(0, values[2])
        self.cb_periodo.set(values[3])
        self.entry_nota.delete(0, tk.END)
        self.entry_nota.insert(0, values[4])
        self.entry_obs_cal.delete(0, tk.END)
        self.entry_obs_cal.insert(0, values[6])

    def _guardar_calificacion(self):
        """Guarda o actualiza una calificación."""
        nombre_est = self.cb_estudiante.get().strip()
        materia    = self.entry_materia.get().strip()
        periodo    = self.cb_periodo.get().strip()
        nota_str   = self.entry_nota.get().strip()
        obs        = self.entry_obs_cal.get().strip()

        if not nombre_est or not materia or not periodo or not nota_str:
            messagebox.showerror("Campos incompletos",
                                 "Completa Estudiante, Materia, Período y Nota.", parent=self.win)
            return
        try:
            nota = float(nota_str)
            if nota < 0 or nota > 10:
                raise ValueError
        except ValueError:
            messagebox.showerror("Nota inválida", "La nota debe ser un número entre 0 y 10.", parent=self.win)
            return

        est_id = self._estudiantes_map.get(nombre_est)
        if not est_id:
            messagebox.showerror("Estudiante no encontrado", "Selecciona un estudiante válido.", parent=self.win)
            return

        registrado_por = self.datos_user.get("nombre", "Sistema")
        self.db.conn.execute("""
            INSERT INTO calificaciones (estudiante_id, materia, periodo, nota, observacion, registrado_por)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(estudiante_id, materia, periodo) DO UPDATE SET
                nota=excluded.nota,
                observacion=excluded.observacion,
                registrado_por=excluded.registrado_por,
                fecha_registro=datetime('now','localtime')
        """, (est_id, materia, periodo, nota, obs, registrado_por))
        self.db.conn.commit()

        # Actualizar promedio general del estudiante en usuarios_academicos
        promedio_filas = self.db.conn.execute(
            "SELECT AVG(nota) as prom FROM calificaciones WHERE estudiante_id=?", (est_id,)
        ).fetchone()
        if promedio_filas and promedio_filas["prom"] is not None:
            self.db.conn.execute(
                "UPDATE usuarios_academicos SET promedio=? WHERE id=?",
                (round(promedio_filas["prom"], 2), est_id)
            )
            self.db.conn.commit()

        messagebox.showinfo("Guardado", f"✅ Calificación guardada correctamente.", parent=self.win)
        self._cargar_tabla_general()

    def _ver_historial(self):
        """Muestra el historial completo de calificaciones del estudiante seleccionado."""
        nombre_est = self.cb_estudiante.get().strip()
        if not nombre_est:
            messagebox.showwarning("Sin selección", "Selecciona un estudiante.", parent=self.win)
            return
        est_id = self._estudiantes_map.get(nombre_est)
        if not est_id:
            return

        filas = self.db.conn.execute("""
            SELECT materia, periodo, nota, observacion, fecha_registro
            FROM calificaciones WHERE estudiante_id=?
            ORDER BY materia, periodo
        """, (est_id,)).fetchall()

        v = tk.Toplevel(self.win)
        v.title(f"📊 Historial — {nombre_est}")
        v.geometry("620x440")
        v.configure(bg=COLOR_FONDO)
        v.grab_set()

        tk.Label(v, text=f"📊  Historial de Calificaciones: {nombre_est}",
                 bg=COLOR_PRIMARIO, fg=COLOR_TEXTO_CLARO,
                 font=("Segoe UI", 11, "bold"), pady=10).pack(fill="x")

        if filas:
            notas = [f["nota"] for f in filas]
            prom  = round(sum(notas) / len(notas), 2)
            aprobadas = sum(1 for n in notas if n >= 6)

            stats = tk.Frame(v, bg=COLOR_FONDO)
            stats.pack(pady=8)
            for lbl, val, col in [
                ("Total materias", len(filas), COLOR_NEUTRO),
                ("Promedio", prom, COLOR_SECUNDARIO if prom >= 6 else COLOR_PELIGRO),
                ("Aprobadas", aprobadas, COLOR_ACENTO),
                ("Reprobadas", len(filas) - aprobadas, COLOR_PELIGRO),
            ]:
                f = tk.Frame(stats, bg=col)
                f.pack(side="left", padx=6, ipadx=14, ipady=6)
                tk.Label(f, text=lbl,   bg=col, fg="white", font=("Segoe UI", 8)).pack()
                tk.Label(f, text=str(val), bg=col, fg="white", font=("Segoe UI", 14, "bold")).pack()

        cols = ("Materia", "Período", "Nota", "Estado", "Observación")
        tbl = ttk.Treeview(v, columns=cols, show="headings", height=10)
        for col in cols:
            tbl.heading(col, text=col)
            tbl.column(col, width=110 if col != "Observación" else 160, anchor="center")
        for f in (filas or []):
            estado = "✅ Aprobado" if f["nota"] >= 6 else "❌ Reprobado"
            tbl.insert("", "end", values=(f["materia"], f["periodo"], f["nota"], estado, f["observacion"] or ""))
        tbl.pack(fill="both", expand=True, padx=14, pady=8)

        if not filas:
            tk.Label(v, text="Sin calificaciones registradas.", bg=COLOR_FONDO,
                     fg=COLOR_NEUTRO, font=("Segoe UI", 10)).pack(pady=20)

        tk.Button(v, text="✖  Cerrar", command=v.destroy,
                  bg=COLOR_NEUTRO, fg=COLOR_TEXTO_CLARO,
                  font=("Segoe UI", 9, "bold"), width=12,
                  relief="flat", cursor="hand2").pack(pady=(0, 10))

    def _reporte_general(self):
        """Reporte estadístico general de calificaciones."""
        filas = self.db.conn.execute("""
            SELECT ua.nombre||' '||ua.apellido as estudiante,
                   c.materia, c.nota
            FROM calificaciones c
            JOIN usuarios_academicos ua ON ua.id = c.estudiante_id
        """).fetchall()

        if not filas:
            messagebox.showwarning("Sin datos", "No hay calificaciones registradas.", parent=self.win)
            return

        notas   = [f["nota"] for f in filas]
        aprobadas = sum(1 for n in notas if n >= 6)

        v = tk.Toplevel(self.win)
        v.title("📊 Reporte General de Calificaciones")
        v.geometry("500x360")
        v.configure(bg=COLOR_FONDO)
        v.grab_set()

        tk.Label(v, text="📊  Reporte General de Calificaciones",
                 bg=COLOR_PRIMARIO, fg=COLOR_TEXTO_CLARO,
                 font=("Segoe UI", 12, "bold"), pady=12).pack(fill="x")

        fs = tk.LabelFrame(v, text=" 📈 Estadísticas Generales ",
                           bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                           font=("Segoe UI", 10, "bold"), padx=14, pady=10)
        fs.pack(fill="x", padx=20, pady=14)

        datos_stats = [
            ("Total registros",   len(filas)),
            ("Promedio general",  round(sum(notas)/len(notas), 2)),
            ("Nota más alta",     max(notas)),
            ("Nota más baja",     min(notas)),
            ("Aprobadas",         aprobadas),
            ("Reprobadas",        len(filas) - aprobadas),
        ]
        for i, (lbl, val) in enumerate(datos_stats):
            tk.Label(fs, text=lbl+":", bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                     font=("Segoe UI", 9, "bold")).grid(
                row=i//2, column=(i%2)*2, sticky="e", padx=(0,8), pady=4)
            color = COLOR_ACENTO if "Aprobadas" in lbl else (
                    COLOR_PELIGRO if "Reprobadas" in lbl else COLOR_SECUNDARIO)
            tk.Label(fs, text=str(val), bg=COLOR_FONDO, fg=color,
                     font=("Segoe UI", 11, "bold")).grid(
                row=i//2, column=(i%2)*2+1, sticky="w", pady=4)

        tk.Button(v, text="✖  Cerrar", command=v.destroy,
                  bg=COLOR_NEUTRO, fg=COLOR_TEXTO_CLARO,
                  font=("Segoe UI", 9, "bold"), width=12,
                  relief="flat", cursor="hand2").pack(pady=16)

    def _eliminar_calificacion(self):
        sel = self.tabla.selection()
        if not sel:
            messagebox.showwarning("Sin selección", "Selecciona una calificación.", parent=self.win)
            return
        id_cal = int(self.tabla.item(sel[0], "values")[0])
        if messagebox.askyesno("Confirmar", "¿Eliminar esta calificación?", parent=self.win):
            self.db.conn.execute("DELETE FROM calificaciones WHERE id=?", (id_cal,))
            self.db.conn.commit()
            self._cargar_tabla_general()
