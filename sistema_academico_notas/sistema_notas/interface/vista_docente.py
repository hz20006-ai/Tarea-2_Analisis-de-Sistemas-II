import tkinter as tk
from tkinter import ttk, messagebox
import json, os

from Datos.datos_usuarios import cargar_datos
from Datos.database import get_db

# Importaciones diferidas para evitar ciclos
# from interface.vista_asistencia import VistaAsistencia
# from interface.vista_calificaciones import VistaCalificaciones

COLOR_PRIMARIO    = "#1a3a5c"
COLOR_SECUNDARIO  = "#2980b9"
COLOR_ACENTO      = "#27ae60"
COLOR_PELIGRO     = "#c0392b"
COLOR_ADVERTENCIA = "#d35400"
COLOR_NEUTRO      = "#7f8c8d"
COLOR_FONDO       = "#ecf0f1"
COLOR_TEXTO_CLARO = "#ffffff"
COLOR_TEXTO_OSCURO= "#2c3e50"


class VistaDocente:
    """
    El Docente tiene acceso total al CRUD más la capacidad de
    generar reporte filtrado por sus cursos asignados.
    """

    TIPOS_USUARIO = ["Estudiante", "Docente", "Administrador"]
    ESTADOS       = ["activo", "inactivo", "egresado", "suspendido"]

    def __init__(self, root, datos_user):
        self.root       = root
        self.datos_user = datos_user
        self.cursos     = datos_user.get("cursos", [])
        self.datos      = cargar_datos()

        self.root.title(f"Docente — {datos_user['nombre']}")
        self.root.geometry("1200x720")
        self.root.configure(bg=COLOR_FONDO)

        self._crear_banner()
        self._crear_interfaz()
        self._cargar_tabla()

    # ── Banner ────────────────────────────────────────────────────────
    def _crear_banner(self):
        banner = tk.Frame(self.root, bg=COLOR_SECUNDARIO)
        banner.pack(fill="x")
        cursos_str = ", ".join(self.cursos) if self.cursos else "Sin cursos asignados"
        tk.Label(
            banner,
            text=f"📚  Docente: {self.datos_user['nombre']}    |    Cursos: {cursos_str}",
            bg=COLOR_SECUNDARIO, fg=COLOR_TEXTO_CLARO,
            font=("Segoe UI", 9, "bold"), pady=5
        ).pack(side="left", padx=12)
        tk.Button(
            banner, text="🚪 Cerrar sesión", command=self.root.destroy,
            bg="#1a5276", fg=COLOR_TEXTO_CLARO,
            font=("Segoe UI", 8, "bold"), relief="flat", cursor="hand2",
            padx=10, pady=3
        ).pack(side="right", padx=10)

    # ── Interfaz completa ─────────────────────────────────────────────
    def _crear_interfaz(self):
        # Header
        header = tk.Frame(self.root, bg=COLOR_PRIMARIO, height=50)
        header.pack(fill="x")
        tk.Label(header, text="🎓  Sistema de Gestión Académica — Panel Docente",
                 bg=COLOR_PRIMARIO, fg=COLOR_TEXTO_CLARO,
                 font=("Segoe UI", 12, "bold"), pady=12).pack()

        # Formulario
        frame_form = tk.LabelFrame(self.root, text=" 📋 Datos del Usuario ",
                                   bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                                   font=("Segoe UI", 10, "bold"), padx=12, pady=8)
        frame_form.pack(fill="x", padx=12, pady=(8, 4))

        campos_izq = [("ID","id"),("Nombre","nombre"),("Apellido","apellido"),
                      ("Tipo Usuario","tipo"),("Grado / Nivel","grado"),
                      ("Matrícula / Código","matricula")]
        campos_der = [("Correo Electrónico","correo"),("Estado","estado"),
                      ("Nota (0-10)","promedio"),("Observación","observacion"),
                      ("Especialidad / Cursos","extra")]

        self.entradas = {}

        for fila, (label, key) in enumerate(campos_izq):
            tk.Label(frame_form, text=label+":", bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                     font=("Segoe UI", 9)).grid(row=fila, column=0, sticky="e",
                                                pady=3, padx=(0,4))
            if key == "tipo":
                w = ttk.Combobox(frame_form, values=self.TIPOS_USUARIO,
                                 width=23, state="readonly")
            else:
                w = tk.Entry(frame_form, width=26, relief="solid", bd=1)
            w.grid(row=fila, column=1, padx=5, pady=3)
            self.entradas[key] = w

        for fila, (label, key) in enumerate(campos_der):
            tk.Label(frame_form, text=label+":", bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                     font=("Segoe UI", 9)).grid(row=fila, column=2, sticky="e",
                                                pady=3, padx=(12,4))
            if key == "estado":
                w = ttk.Combobox(frame_form, values=self.ESTADOS,
                                 width=23, state="readonly")
            else:
                w = tk.Entry(frame_form, width=26, relief="solid", bd=1)
            w.grid(row=fila, column=3, padx=5, pady=3)
            self.entradas[key] = w

        tk.Label(frame_form, text="Historial Académico:", bg=COLOR_FONDO,
                 fg=COLOR_PRIMARIO, font=("Segoe UI", 9)).grid(
            row=6, column=0, sticky="e", pady=3, padx=(0,4))
        e_hist = tk.Entry(frame_form, width=80, relief="solid", bd=1)
        e_hist.grid(row=6, column=1, columnspan=3, padx=5, pady=3, sticky="ew")
        self.entradas["historial"] = e_hist

        # Botones
        frame_btn = tk.Frame(self.root, bg=COLOR_FONDO)
        frame_btn.pack(pady=8)
        botones = [
            ("➕  Agregar",            self._agregar,              COLOR_ACENTO),
            ("💾  Guardar Estudiante", self._guardar_estudiante,   "#1abc9c"),
            ("✏️  Actualizar",         self._actualizar,           COLOR_SECUNDARIO),
            ("🗑️  Eliminar",           self._eliminar,             COLOR_PELIGRO),
            ("📅  Asistencia",          self._abrir_asistencia,    "#8e44ad"),
            ("📝  Calificaciones",      self._abrir_calificaciones, "#16a085"),
            ("📊  Reporte mis cursos",  self._reporte_cursos,      COLOR_ADVERTENCIA),
            ("📊  Reporte general",     self._reporte_general,     COLOR_PRIMARIO),
        ]
        for texto, cmd, color in botones:
            tk.Button(frame_btn, text=texto, command=cmd,
                      bg=color, fg=COLOR_TEXTO_CLARO,
                      font=("Segoe UI", 9, "bold"),
                      width=18, padx=6, pady=4,
                      relief="flat", cursor="hand2").pack(side="left", padx=4)

        # Tabla
        frame_tabla = tk.Frame(self.root, bg=COLOR_FONDO)
        frame_tabla.pack(fill="both", expand=True, padx=12, pady=(0,8))

        cols = ("ID","Nombre","Apellido","Tipo","Grado","Estado","Nota","Correo","Matrícula/Código")
        self.tabla = ttk.Treeview(frame_tabla, columns=cols, show="headings", height=14)
        anchos = [50,120,120,110,160,110,80,200,110]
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

        self.var_status = tk.StringVar(value="Sistema listo.")
        tk.Label(self.root, textvariable=self.var_status,
                 bg=COLOR_PRIMARIO, fg=COLOR_TEXTO_CLARO,
                 font=("Segoe UI", 9), anchor="w", padx=10).pack(fill="x", side="bottom")

    # ── Tabla ─────────────────────────────────────────────────────────
    def _cargar_tabla(self):
        self.datos = get_db().listar_academicos()
        for item in self.tabla.get_children():
            self.tabla.delete(item)
        for u in self.datos:
            self.tabla.insert("", "end", values=(
                u.get("id"), u.get("nombre"), u.get("apellido"),
                u.get("tipo"), u.get("grado"), u.get("estado"),
                u.get("promedio"), u.get("correo"), u.get("matricula","N/A")
            ))
        self.var_status.set(f"Total registros: {len(self.datos)}")

    def _seleccionar_fila(self, event):
        sel = self.tabla.selection()
        if not sel:
            return
        id_sel = int(self.tabla.item(sel[0], "values")[0])
        reg = next((u for u in self.datos if u["id"] == id_sel), None)
        if not reg:
            return
        mapping = {
            "id": str(reg.get("id","")), "nombre": reg.get("nombre",""),
            "apellido": reg.get("apellido",""), "tipo": reg.get("tipo",""),
            "grado": reg.get("grado",""), "matricula": reg.get("matricula",""),
            "correo": reg.get("correo",""), "estado": reg.get("estado",""),
            "promedio": str(reg.get("promedio","")), "observacion": reg.get("observacion",""),
            "extra": reg.get("extra",""), "historial": reg.get("historial_academico",""),
        }
        for key, valor in mapping.items():
            w = self.entradas[key]
            if isinstance(w, ttk.Combobox):
                w.set(valor)
            else:
                w.delete(0, tk.END); w.insert(0, valor)

    # ── CRUD ──────────────────────────────────────────────────────────
    def _leer_entradas(self):
        id_val    = self.entradas["id"].get().strip()
        nombre    = self.entradas["nombre"].get().strip()
        apellido  = self.entradas["apellido"].get().strip()
        tipo      = self.entradas["tipo"].get().strip()
        grado     = self.entradas["grado"].get().strip()
        matricula = self.entradas["matricula"].get().strip()
        correo    = self.entradas["correo"].get().strip()
        estado    = self.entradas["estado"].get().strip()
        promedio_s= self.entradas["promedio"].get().strip()
        observ    = self.entradas["observacion"].get().strip()
        extra     = self.entradas["extra"].get().strip()
        historial = self.entradas["historial"].get().strip()
        if not id_val or not nombre or not tipo:
            raise ValueError("ID, Nombre y Tipo son obligatorios.")
        if not id_val.isdigit():
            raise ValueError("El ID debe ser un número entero.")
        promedio = float(promedio_s) if promedio_s else 0.0
        if promedio < 0 or promedio > 10:
            raise ValueError("La nota debe estar entre 0 y 10.")
        return {"id": int(id_val), "nombre": nombre, "apellido": apellido,
                "tipo": tipo, "grado": grado, "matricula": matricula,
                "correo": correo, "estado": estado, "promedio": promedio,
                "observacion": observ, "extra": extra,
                "historial_academico": historial}

    def _agregar(self):
        """Agrega el registro en memoria y en la tabla visible.
        Para que aparezca en Calificaciones, presiona 💾 Guardar Estudiante."""
        try:
            nuevo = self._leer_entradas()
            if any(u["id"] == nuevo["id"] for u in self.datos):
                messagebox.showerror("Error", f"Ya existe ID {nuevo['id']}.")
                return
            self.datos.append(nuevo)
            self._cargar_tabla()
            messagebox.showinfo(
                "Agregado en tabla",
                f"✅ '{nuevo['nombre']} {nuevo['apellido']}' aparece en la tabla.\n\n"
                "Presiona  💾 Guardar Estudiante  para guardarlo en la base de datos\n"
                "y que aparezca disponible en Calificaciones y Asistencia."
            )
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def _guardar_estudiante(self):
        """Guarda definitivamente el estudiante en SQLite para que aparezca
        en el módulo de Calificaciones y Asistencia."""
        try:
            nuevo = self._leer_entradas()
        except ValueError as e:
            messagebox.showerror("Error de validación", str(e))
            return

        db = get_db()

        # Verificar si ya existe en la BD por ID
        existente = db.obtener_academico(nuevo["id"])
        if existente:
            # Actualizar
            ok = db.actualizar_academico({
                "id":                  nuevo["id"],
                "nombre":              nuevo["nombre"],
                "apellido":            nuevo["apellido"],
                "tipo":                nuevo["tipo"],
                "correo":              nuevo["correo"],
                "estado":              nuevo["estado"],
                "grado":               nuevo["grado"],
                "historial_academico": nuevo["historial_academico"],
                "promedio":            nuevo["promedio"],
                "observacion":         nuevo["observacion"],
                "matricula":           nuevo["matricula"],
                "extra":               nuevo["extra"],
            })
            if ok:
                self.datos = db.listar_academicos()
                self._cargar_tabla()
                self._limpiar()
                messagebox.showinfo(
                    "Actualizado",
                    f"✅ '{nuevo['nombre']} {nuevo['apellido']}' actualizado en la base de datos.\n"
                    "Ya aparecerá correctamente en Calificaciones y Asistencia."
                )
            else:
                messagebox.showerror("Error", "No se pudo actualizar en la base de datos.")
        else:
            # Insertar nuevo — sin pasar ID para que SQLite lo auto-asigne
            datos_insert = {
                "nombre":              nuevo["nombre"],
                "apellido":            nuevo["apellido"],
                "tipo":                nuevo["tipo"],
                "correo":              nuevo["correo"],
                "estado":              nuevo["estado"],
                "grado":               nuevo["grado"],
                "historial_academico": nuevo["historial_academico"],
                "promedio":            nuevo["promedio"],
                "observacion":         nuevo["observacion"],
                "matricula":           nuevo["matricula"],
                "extra":               nuevo["extra"],
            }
            ok = db.agregar_academico(datos_insert)
            if ok:
                self.datos = db.listar_academicos()
                self._cargar_tabla()
                self._limpiar()
                messagebox.showinfo(
                    "Guardado",
                    f"✅ '{nuevo['nombre']} {nuevo['apellido']}' guardado correctamente.\n"
                    "Ya aparece disponible en Calificaciones y Asistencia."
                )
            else:
                messagebox.showerror("Error", "No se pudo guardar en la base de datos.")

    def _actualizar(self):
        try:
            nuevo = self._leer_entradas()
            db = get_db()
            ok = db.actualizar_academico({
                "id":                  nuevo["id"],
                "nombre":              nuevo["nombre"],
                "apellido":            nuevo["apellido"],
                "tipo":                nuevo["tipo"],
                "correo":              nuevo["correo"],
                "estado":              nuevo["estado"],
                "grado":               nuevo["grado"],
                "historial_academico": nuevo["historial_academico"],
                "promedio":            nuevo["promedio"],
                "observacion":         nuevo["observacion"],
                "matricula":           nuevo["matricula"],
                "extra":               nuevo["extra"],
            })
            if ok:
                self.datos = db.listar_academicos()
                self._cargar_tabla()
                self._limpiar()
                messagebox.showinfo("Éxito", "✅ Datos actualizados.")
            else:
                messagebox.showwarning("No encontrado", f"No existe ID {nuevo['id']} en la base de datos.")
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def _eliminar(self):
        id_s = self.entradas["id"].get().strip()
        if not id_s or not id_s.isdigit():
            messagebox.showerror("Error", "Ingresa un ID válido.")
            return
        id_buscar = int(id_s)
        db = get_db()
        reg = db.obtener_academico(id_buscar)
        if reg:
            if messagebox.askyesno("Confirmar", f"¿Eliminar a '{reg['nombre']}'?"):
                db.eliminar_academico(id_buscar)
                self.datos = db.listar_academicos()
                self._cargar_tabla()
                self._limpiar()
        else:
            messagebox.showwarning("No encontrado", f"No existe ID {id_buscar}.")

    def _abrir_asistencia(self):
        """Abre el módulo de registro de asistencia."""
        from interface.vista_asistencia import VistaAsistencia
        VistaAsistencia(self.root, self.datos_user)

    def _abrir_calificaciones(self):
        """Abre el módulo de registro de calificaciones."""
        from interface.vista_calificaciones import VistaCalificaciones
        VistaCalificaciones(self.root, self.datos_user)

    def _limpiar(self):
        for w in self.entradas.values():
            if isinstance(w, ttk.Combobox):
                w.set("")
            else:
                w.delete(0, tk.END)

    # ── Reportes ──────────────────────────────────────────────────────
    def _reporte_cursos(self):
        """Reporte filtrado solo por los cursos del docente."""
        estudiantes = [u for u in self.datos if u.get("tipo") == "Estudiante"
                       and any(c.lower() in (u.get("extra","") or "").lower()
                               for c in self.cursos)]
        titulo = f"Reporte: Mis Cursos ({', '.join(self.cursos)})"
        _ventana_reporte(self.root, titulo, estudiantes, self.cursos)

    def _reporte_general(self):
        """Reporte de todos los registros."""
        _ventana_reporte(self.root, "Reporte General del Sistema", self.datos)


# ── Ventana de reporte reutilizable ───────────────────────────────────
def _ventana_reporte(parent, titulo, datos, cursos_filtro=None):
    if not datos:
        messagebox.showwarning("Sin datos", "No hay registros para el reporte.", parent=parent)
        return

    v = tk.Toplevel(parent)
    v.title(f"📊 {titulo}")
    v.geometry("720x560")
    v.configure(bg=COLOR_FONDO)
    v.grab_set()

    tk.Label(v, text=f"📊  {titulo}", bg=COLOR_PRIMARIO, fg=COLOR_TEXTO_CLARO,
             font=("Segoe UI", 12, "bold"), pady=12).pack(fill="x")

    # Stats
    notas = []
    tipos = {}
    for u in datos:
        tipos[u.get("tipo","?")] = tipos.get(u.get("tipo","?"), 0) + 1
        try: notas.append(float(u.get("promedio", 0)))
        except: pass

    fs = tk.LabelFrame(v, text=" 📈 Estadísticas ", bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                       font=("Segoe UI", 10, "bold"), padx=14, pady=8)
    fs.pack(fill="x", padx=14, pady=(10,4))
    stats = [
        ("Total registros", str(len(datos))),
        ("Nota promedio",   f"{round(sum(notas)/len(notas),2)} / 10" if notas else "N/A"),
        ("Nota más alta",   str(max(notas)) if notas else "N/A"),
        ("Nota más baja",   str(min(notas)) if notas else "N/A"),
    ]
    for i,(l,val) in enumerate(stats):
        tk.Label(fs, text=l+":", bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                 font=("Segoe UI", 9)).grid(row=i//2, column=(i%2)*2, sticky="e", padx=(0,4), pady=3)
        tk.Label(fs, text=val, bg=COLOR_FONDO, fg=COLOR_SECUNDARIO,
                 font=("Segoe UI", 9, "bold")).grid(row=i//2, column=(i%2)*2+1, sticky="w", pady=3)

    # Por tipo
    fb = tk.Frame(v, bg=COLOR_FONDO)
    fb.pack(fill="x", padx=14, pady=4)
    fsec = tk.LabelFrame(fb, text=" 👤 Por Tipo ", bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                         font=("Segoe UI", 10, "bold"), padx=10, pady=6)
    fsec.pack(side="left", fill="both", expand=True)
    for k, val in tipos.items():
        tk.Label(fsec, text=f"  {k}: {val}", bg=COLOR_FONDO, fg=COLOR_SECUNDARIO,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")

    if cursos_filtro:
        fsec2 = tk.LabelFrame(fb, text=" 📚 Cursos filtrados ", bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                              font=("Segoe UI", 10, "bold"), padx=10, pady=6)
        fsec2.pack(side="left", fill="both", expand=True, padx=(6,0))
        for c in cursos_filtro:
            tk.Label(fsec2, text=f"  • {c}", bg=COLOR_FONDO, fg=COLOR_SECUNDARIO,
                     font=("Segoe UI", 9)).pack(anchor="w")

    # Tabla
    ft = tk.LabelFrame(v, text=" 📋 Detalle ", bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                       font=("Segoe UI", 10, "bold"), padx=8, pady=6)
    ft.pack(fill="both", expand=True, padx=14, pady=(4,10))
    cols = ("Nombre","Apellido","Tipo","Estado","Nota","Matrícula")
    tbl = ttk.Treeview(ft, columns=cols, show="headings", height=8)
    for col in cols:
        tbl.heading(col, text=col)
        tbl.column(col, width=105, anchor="center")
    for u in datos:
        tbl.insert("","end", values=(u.get("nombre"), u.get("apellido"),
                                     u.get("tipo"), u.get("estado"),
                                     u.get("promedio","N/A"), u.get("matricula","N/A")))
    sb = ttk.Scrollbar(ft, orient="vertical", command=tbl.yview)
    tbl.configure(yscrollcommand=sb.set)
    tbl.pack(side="left", fill="both", expand=True)
    sb.pack(side="right", fill="y")

    tk.Button(v, text="✖  Cerrar", command=v.destroy,
              bg=COLOR_NEUTRO, fg=COLOR_TEXTO_CLARO,
              font=("Segoe UI", 9, "bold"), width=12,
              relief="flat", cursor="hand2").pack(pady=(0,10))
