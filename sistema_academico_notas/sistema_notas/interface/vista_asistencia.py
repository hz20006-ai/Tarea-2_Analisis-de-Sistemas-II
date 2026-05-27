"""
vista_asistencia.py
===================
Módulo de registro y consulta de asistencia estudiantil.
Accesible desde VistaDocente y VistaAdmin.
Permite registrar asistencia diaria por estudiante y generar reportes.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime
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


class VistaAsistencia:
    """
    Interfaz para registrar y consultar asistencia de estudiantes.
    Usada tanto por docentes como por administradores.
    """

    def __init__(self, parent, datos_user=None):
        self.db         = get_db()
        self.datos_user = datos_user or {}

        self.win = tk.Toplevel(parent)
        self.win.title("📅  Registro de Asistencia")
        self.win.geometry("900x620")
        self.win.configure(bg=COLOR_FONDO)
        self.win.grab_set()
        self._centrar(900, 620)
        self._asegurar_tabla_asistencia()
        self._construir_ui()
        self._cargar_estudiantes()

    def _centrar(self, w, h):
        self.win.update_idletasks()
        x = (self.win.winfo_screenwidth()  - w) // 2
        y = (self.win.winfo_screenheight() - h) // 2
        self.win.geometry(f"{w}x{h}+{x}+{y}")

    def _asegurar_tabla_asistencia(self):
        """Crea la tabla de asistencia si no existe."""
        self.db.conn.execute("""
            CREATE TABLE IF NOT EXISTS asistencia (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                estudiante_id INTEGER NOT NULL,
                fecha         TEXT    NOT NULL,
                presente      INTEGER NOT NULL DEFAULT 1,
                justificado   INTEGER NOT NULL DEFAULT 0,
                observacion   TEXT    DEFAULT '',
                registrado_por TEXT   DEFAULT '',
                UNIQUE(estudiante_id, fecha)
            )
        """)
        self.db.conn.commit()

    def _construir_ui(self):
        # Header
        tk.Label(self.win,
                 text="📅  Registro de Asistencia Estudiantil",
                 bg=COLOR_PRIMARIO, fg=COLOR_TEXTO_CLARO,
                 font=("Segoe UI", 13, "bold"), pady=12).pack(fill="x")

        # Panel fecha y filtros
        top_frame = tk.Frame(self.win, bg=COLOR_FONDO)
        top_frame.pack(fill="x", padx=14, pady=(10, 4))

        tk.Label(top_frame, text="Fecha:", bg=COLOR_FONDO, fg=COLOR_TEXTO_OSCURO,
                 font=("Segoe UI", 10, "bold")).pack(side="left", padx=(0,4))
        self.entry_fecha = tk.Entry(top_frame, width=14, relief="solid", bd=1,
                                    font=("Segoe UI", 10))
        self.entry_fecha.insert(0, date.today().isoformat())
        self.entry_fecha.pack(side="left", padx=(0, 12))

        tk.Button(top_frame, text="🔍  Cargar asistencia de esta fecha",
                  command=self._cargar_asistencia_fecha,
                  bg=COLOR_SECUNDARIO, fg=COLOR_TEXTO_CLARO,
                  font=("Segoe UI", 9, "bold"), relief="flat",
                  cursor="hand2", padx=10, pady=4).pack(side="left", padx=4)

        tk.Button(top_frame, text="💾  Guardar registros",
                  command=self._guardar_asistencia,
                  bg=COLOR_ACENTO, fg=COLOR_TEXTO_CLARO,
                  font=("Segoe UI", 9, "bold"), relief="flat",
                  cursor="hand2", padx=10, pady=4).pack(side="left", padx=4)

        tk.Button(top_frame, text="📊  Reporte por estudiante",
                  command=self._reporte_estudiante,
                  bg=COLOR_ADVERTENCIA, fg=COLOR_TEXTO_CLARO,
                  font=("Segoe UI", 9, "bold"), relief="flat",
                  cursor="hand2", padx=10, pady=4).pack(side="left", padx=4)

        # Tabla de estudiantes con checkboxes de asistencia
        frame_tabla = tk.LabelFrame(self.win, text=" 📋 Lista de Estudiantes ",
                                    bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                                    font=("Segoe UI", 10, "bold"), padx=8, pady=6)
        frame_tabla.pack(fill="both", expand=True, padx=14, pady=(6, 6))

        cols = ("ID", "Nombre", "Apellido", "Grado", "Matrícula",
                "Presente", "Justificado", "Observación")
        self.tabla = ttk.Treeview(frame_tabla, columns=cols, show="headings", height=14)

        anchos = [50, 130, 130, 120, 110, 80, 90, 180]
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
        self.tabla.bind("<Double-1>", self._editar_asistencia_fila)

        # Panel edición rápida
        edit_frame = tk.LabelFrame(self.win, text=" ✏️ Editar registro seleccionado ",
                                   bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                                   font=("Segoe UI", 9, "bold"), padx=10, pady=6)
        edit_frame.pack(fill="x", padx=14, pady=(0, 8))

        self.var_presente    = tk.BooleanVar(value=True)
        self.var_justificado = tk.BooleanVar(value=False)

        tk.Checkbutton(edit_frame, text="Presente",   variable=self.var_presente,
                       bg=COLOR_FONDO, font=("Segoe UI", 9),
                       fg=COLOR_ACENTO).pack(side="left", padx=6)
        tk.Checkbutton(edit_frame, text="Justificado", variable=self.var_justificado,
                       bg=COLOR_FONDO, font=("Segoe UI", 9),
                       fg=COLOR_ADVERTENCIA).pack(side="left", padx=6)

        tk.Label(edit_frame, text="Observación:", bg=COLOR_FONDO,
                 font=("Segoe UI", 9)).pack(side="left", padx=(10, 4))
        self.entry_obs = tk.Entry(edit_frame, width=30, relief="solid", bd=1)
        self.entry_obs.pack(side="left", padx=4)

        tk.Button(edit_frame, text="✅ Aplicar",
                  command=self._aplicar_edicion,
                  bg=COLOR_SECUNDARIO, fg=COLOR_TEXTO_CLARO,
                  font=("Segoe UI", 8, "bold"), relief="flat",
                  cursor="hand2", padx=8, pady=3).pack(side="left", padx=6)

        # Status bar
        self.var_status = tk.StringVar(value="Listo.")
        tk.Label(self.win, textvariable=self.var_status,
                 bg=COLOR_PRIMARIO, fg=COLOR_TEXTO_CLARO,
                 font=("Segoe UI", 9), anchor="w", padx=10).pack(fill="x", side="bottom")

        # Almacén de datos de asistencia editados {id_estudiante: {presente, justificado, obs}}
        self._registros = {}

    def _cargar_estudiantes(self):
        """Carga la lista de estudiantes de la BD."""
        filas = self.db.conn.execute(
            "SELECT id, nombre, apellido, grado, matricula FROM usuarios_academicos "
            "WHERE tipo='Estudiante' ORDER BY apellido, nombre"
        ).fetchall()
        self._estudiantes = [dict(f) for f in filas]
        self._poblar_tabla()

    def _poblar_tabla(self):
        for item in self.tabla.get_children():
            self.tabla.delete(item)
        for e in self._estudiantes:
            reg = self._registros.get(e["id"], {})
            presente    = "✅" if reg.get("presente", True)    else "❌"
            justificado = "✅" if reg.get("justificado", False) else "—"
            obs = reg.get("observacion", "")
            self.tabla.insert("", "end", iid=str(e["id"]), values=(
                e["id"], e["nombre"], e["apellido"],
                e.get("grado", ""), e.get("matricula", ""),
                presente, justificado, obs
            ))
        self.var_status.set(f"Estudiantes cargados: {len(self._estudiantes)}")

    def _cargar_asistencia_fecha(self):
        """Carga asistencia ya registrada para la fecha indicada."""
        fecha = self.entry_fecha.get().strip()
        try:
            datetime.strptime(fecha, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Fecha inválida", "Usa el formato YYYY-MM-DD.", parent=self.win)
            return
        filas = self.db.conn.execute(
            "SELECT estudiante_id, presente, justificado, observacion "
            "FROM asistencia WHERE fecha=?", (fecha,)
        ).fetchall()
        self._registros = {
            f["estudiante_id"]: {
                "presente":    bool(f["presente"]),
                "justificado": bool(f["justificado"]),
                "observacion": f["observacion"] or ""
            }
            for f in filas
        }
        self._poblar_tabla()
        self.var_status.set(f"Asistencia cargada para {fecha} — {len(filas)} registros encontrados.")

    def _editar_asistencia_fila(self, event):
        """Al doble-click, carga los datos de la fila en el panel de edición."""
        sel = self.tabla.selection()
        if not sel:
            return
        values = self.tabla.item(sel[0], "values")
        id_est = int(values[0])
        reg = self._registros.get(id_est, {"presente": True, "justificado": False, "observacion": ""})
        self.var_presente.set(reg.get("presente", True))
        self.var_justificado.set(reg.get("justificado", False))
        self.entry_obs.delete(0, tk.END)
        self.entry_obs.insert(0, reg.get("observacion", ""))
        self._id_en_edicion = id_est

    def _aplicar_edicion(self):
        """Aplica los valores del panel de edición a la fila seleccionada."""
        if not hasattr(self, "_id_en_edicion"):
            messagebox.showwarning("Sin selección", "Haz doble-click en un estudiante primero.", parent=self.win)
            return
        self._registros[self._id_en_edicion] = {
            "presente":    self.var_presente.get(),
            "justificado": self.var_justificado.get(),
            "observacion": self.entry_obs.get().strip()
        }
        self._poblar_tabla()

    def _guardar_asistencia(self):
        """Persiste todos los registros de asistencia en la BD."""
        fecha = self.entry_fecha.get().strip()
        try:
            datetime.strptime(fecha, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Fecha inválida", "Usa el formato YYYY-MM-DD.", parent=self.win)
            return

        registrado_por = self.datos_user.get("nombre", "Sistema")
        guardados = 0
        for e in self._estudiantes:
            reg = self._registros.get(e["id"], {"presente": True, "justificado": False, "observacion": ""})
            self.db.conn.execute("""
                INSERT INTO asistencia (estudiante_id, fecha, presente, justificado, observacion, registrado_por)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(estudiante_id, fecha) DO UPDATE SET
                    presente=excluded.presente,
                    justificado=excluded.justificado,
                    observacion=excluded.observacion,
                    registrado_por=excluded.registrado_por
            """, (e["id"], fecha, 1 if reg["presente"] else 0,
                  1 if reg["justificado"] else 0,
                  reg["observacion"], registrado_por))
            guardados += 1
        self.db.conn.commit()
        messagebox.showinfo("Guardado", f"✅ Asistencia guardada: {guardados} registros para {fecha}.", parent=self.win)
        self.var_status.set(f"Guardado: {guardados} registros para {fecha}.")

    def _reporte_estudiante(self):
        """Muestra historial de asistencia de un estudiante seleccionado."""
        sel = self.tabla.selection()
        if not sel:
            messagebox.showwarning("Sin selección", "Selecciona un estudiante.", parent=self.win)
            return
        id_est = int(self.tabla.item(sel[0], "values")[0])
        nombre = self.tabla.item(sel[0], "values")[1] + " " + self.tabla.item(sel[0], "values")[2]

        filas = self.db.conn.execute(
            "SELECT fecha, presente, justificado, observacion FROM asistencia "
            "WHERE estudiante_id=? ORDER BY fecha DESC", (id_est,)
        ).fetchall()

        v = tk.Toplevel(self.win)
        v.title(f"📊 Asistencia — {nombre}")
        v.geometry("560x420")
        v.configure(bg=COLOR_FONDO)
        v.grab_set()

        tk.Label(v, text=f"📊  Historial de Asistencia: {nombre}",
                 bg=COLOR_PRIMARIO, fg=COLOR_TEXTO_CLARO,
                 font=("Segoe UI", 11, "bold"), pady=10).pack(fill="x")

        if filas:
            total     = len(filas)
            presentes = sum(1 for f in filas if f["presente"])
            ausencias = total - presentes
            pct       = round(presentes / total * 100, 1) if total else 0

            stats = tk.Frame(v, bg=COLOR_FONDO)
            stats.pack(pady=8)
            for lbl, val in [("Total días", total), ("Presentes", presentes),
                             ("Ausencias", ausencias), ("% Asistencia", f"{pct}%")]:
                f = tk.Frame(stats, bg=COLOR_SECUNDARIO if "Prese" in lbl or "%" in lbl else COLOR_NEUTRO)
                f.pack(side="left", padx=6, ipadx=12, ipady=6)
                tk.Label(f, text=lbl, bg=f["bg"], fg="white", font=("Segoe UI", 8)).pack()
                tk.Label(f, text=str(val), bg=f["bg"], fg="white", font=("Segoe UI", 14, "bold")).pack()

        cols = ("Fecha", "Presente", "Justificado", "Observación")
        tbl = ttk.Treeview(v, columns=cols, show="headings", height=10)
        for col in cols:
            tbl.heading(col, text=col)
            tbl.column(col, width=120 if col != "Observación" else 180, anchor="center")
        for f in (filas or []):
            tbl.insert("", "end", values=(
                f["fecha"],
                "✅ Sí" if f["presente"]    else "❌ No",
                "✅ Sí" if f["justificado"] else "—",
                f["observacion"] or ""
            ))
        tbl.pack(fill="both", expand=True, padx=14, pady=8)

        if not filas:
            tk.Label(v, text="Sin registros de asistencia.", bg=COLOR_FONDO,
                     fg=COLOR_NEUTRO, font=("Segoe UI", 10)).pack(pady=20)

        tk.Button(v, text="✖  Cerrar", command=v.destroy,
                  bg=COLOR_NEUTRO, fg=COLOR_TEXTO_CLARO,
                  font=("Segoe UI", 9, "bold"), width=12,
                  relief="flat", cursor="hand2").pack(pady=(0, 10))
