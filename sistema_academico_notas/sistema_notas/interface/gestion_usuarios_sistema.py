"""
gestion_usuarios_sistema.py
===========================
Ventana para que el Administrador gestione las credenciales de acceso:
crear usuarios, cambiar contraseñas, activar/desactivar, eliminar.
Accesible desde VistaAdmin.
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

ROLES = ["Administrador", "Docente", "Estudiante", "Encargado"]


class GestionUsuariosSistema:
    def __init__(self, parent):
        self.db  = get_db()
        self.win = tk.Toplevel(parent)
        self.win.title("🔐 Gestión de Usuarios del Sistema")
        self.win.geometry("960x620")
        self.win.configure(bg=COLOR_FONDO)
        self.win.grab_set()
        self._construir_ui()
        self._cargar_tabla()

    # ── UI ────────────────────────────────────────────────────────────
    def _construir_ui(self):
        # Header
        tk.Label(self.win,
                 text="🔐  Gestión de Usuarios del Sistema  —  Credenciales y Roles",
                 bg=COLOR_PRIMARIO, fg=COLOR_TEXTO_CLARO,
                 font=("Segoe UI", 12, "bold"), pady=12).pack(fill="x")

        # ── Formulario ─────────────────────────────────────────────
        form = tk.LabelFrame(self.win, text=" ➕ Nuevo usuario / Editar ",
                             bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                             font=("Segoe UI", 10, "bold"), padx=14, pady=10)
        form.pack(fill="x", padx=14, pady=(10, 4))

        # Fila 1
        campos_f1 = [
            ("Usuario",    "e_usuario",  False),
            ("Nombre",     "e_nombre",   False),
            ("ID Registro académico", "e_id_ref", False),
        ]
        for col, (lbl, attr, _) in enumerate(campos_f1):
            tk.Label(form, text=lbl+":", bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                     font=("Segoe UI", 9, "bold")).grid(
                row=0, column=col*2, sticky="e", padx=(8,2), pady=4)
            e = tk.Entry(form, width=22, relief="solid", bd=1)
            e.grid(row=0, column=col*2+1, padx=(0,10), pady=4)
            setattr(self, attr, e)

        # Fila 2
        tk.Label(form, text="Rol:", bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                 font=("Segoe UI", 9, "bold")).grid(
            row=1, column=0, sticky="e", padx=(8,2), pady=4)
        self.cb_rol = ttk.Combobox(form, values=ROLES, state="readonly", width=20)
        self.cb_rol.grid(row=1, column=1, padx=(0,10), pady=4)
        self.cb_rol.bind("<<ComboboxSelected>>", self._toggle_extra)

        tk.Label(form, text="Contraseña:", bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                 font=("Segoe UI", 9, "bold")).grid(
            row=1, column=2, sticky="e", padx=(8,2), pady=4)
        self.e_password = tk.Entry(form, width=22, relief="solid", bd=1, show="●")
        self.e_password.grid(row=1, column=3, padx=(0,10), pady=4)

        tk.Label(form, text="Confirmar:", bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                 font=("Segoe UI", 9, "bold")).grid(
            row=1, column=4, sticky="e", padx=(8,2), pady=4)
        self.e_confirmar = tk.Entry(form, width=22, relief="solid", bd=1, show="●")
        self.e_confirmar.grid(row=1, column=5, padx=(0,8), pady=4)

        # Fila 3 — campos extra (docente/encargado)
        self.frame_extra = tk.Frame(form, bg=COLOR_FONDO)
        self.frame_extra.grid(row=2, column=0, columnspan=6, sticky="w", padx=8)

        tk.Label(self.frame_extra, text="Cursos (Docente, separados por coma):",
                 bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                 font=("Segoe UI", 9)).pack(side="left", padx=(0,4))
        self.e_cursos = tk.Entry(self.frame_extra, width=30, relief="solid", bd=1)
        self.e_cursos.pack(side="left", padx=(0,16))

        tk.Label(self.frame_extra, text="ID Estudiante (Encargado):",
                 bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                 font=("Segoe UI", 9)).pack(side="left", padx=(0,4))
        self.e_est_id = tk.Entry(self.frame_extra, width=10, relief="solid", bd=1)
        self.e_est_id.pack(side="left", padx=(0,8))

        tk.Label(self.frame_extra, text="Nombre Estudiante:",
                 bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                 font=("Segoe UI", 9)).pack(side="left", padx=(0,4))
        self.e_est_nom = tk.Entry(self.frame_extra, width=20, relief="solid", bd=1)
        self.e_est_nom.pack(side="left")

        # Botones acción
        frame_btn = tk.Frame(self.win, bg=COLOR_FONDO)
        frame_btn.pack(pady=6)

        botones = [
            ("➕ Crear usuario",       self._crear,              COLOR_ACENTO),
            ("🔑 Cambiar contraseña",  self._cambiar_password,   COLOR_SECUNDARIO),
            ("✅ Activar",             self._activar,            COLOR_PRIMARIO),
            ("⛔ Desactivar",          self._desactivar,         COLOR_ADVERTENCIA),
            ("🗑️ Eliminar",            self._eliminar,           COLOR_PELIGRO),
            ("🔄 Limpiar",             self._limpiar,            COLOR_NEUTRO),
        ]
        for txt, cmd, col in botones:
            tk.Button(frame_btn, text=txt, command=cmd,
                      bg=col, fg=COLOR_TEXTO_CLARO,
                      font=("Segoe UI", 9, "bold"),
                      relief="flat", cursor="hand2",
                      padx=10, pady=5).pack(side="left", padx=3)

        # ── Tabla de usuarios ──────────────────────────────────────
        frame_t = tk.LabelFrame(self.win, text=" 👥 Usuarios registrados ",
                                bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                                font=("Segoe UI", 10, "bold"), padx=8, pady=6)
        frame_t.pack(fill="both", expand=True, padx=14, pady=(4, 10))

        cols = ("ID", "Usuario", "Rol", "Nombre", "ID Ref.", "Activo", "Último acceso")
        self.tabla = ttk.Treeview(frame_t, columns=cols, show="headings", height=10)
        anchos = [40, 110, 120, 180, 60, 70, 170]
        for col, ancho in zip(cols, anchos):
            self.tabla.heading(col, text=col)
            self.tabla.column(col, width=ancho, anchor="center")
        sb = ttk.Scrollbar(frame_t, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=sb.set)
        self.tabla.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.tabla.bind("<<TreeviewSelect>>", self._seleccionar)

        # Log rápido
        frame_log = tk.LabelFrame(self.win, text=" 📋 Últimos accesos ",
                                   bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                                   font=("Segoe UI", 9, "bold"), padx=8, pady=4)
        frame_log.pack(fill="x", padx=14, pady=(0, 10))

        cols_log = ("Usuario", "Fecha", "Resultado")
        self.tabla_log = ttk.Treeview(frame_log, columns=cols_log,
                                       show="headings", height=4)
        for c in cols_log:
            self.tabla_log.heading(c, text=c)
            self.tabla_log.column(c, width=220, anchor="center")
        self.tabla_log.pack(fill="x")
        self._cargar_log()

    # ── Helpers ───────────────────────────────────────────────────────
    def _toggle_extra(self, event=None):
        """Muestra/oculta campos según el rol."""
        pass  # Los campos siempre visibles; el usuario llena lo que aplica

    def _cargar_tabla(self):
        for item in self.tabla.get_children():
            self.tabla.delete(item)
        for u in self.db.listar_usuarios_sistema():
            self.tabla.insert("", "end", values=(
                u["id"], u["usuario"], u["rol"], u["nombre"],
                u.get("id_referencia",""), "✅" if u["activo"] else "⛔",
                u.get("ultimo_acceso","Nunca")
            ))

    def _cargar_log(self):
        for item in self.tabla_log.get_children():
            self.tabla_log.delete(item)
        for l in self.db.obtener_log(20):
            self.tabla_log.insert("", "end", values=(
                l["usuario"], l["fecha"],
                "✅ Exitoso" if l["exitoso"] else "❌ Fallido"
            ))

    def _seleccionar(self, event):
        sel = self.tabla.selection()
        if not sel:
            return
        vals = self.tabla.item(sel[0], "values")
        # usuario, nombre, id_ref
        self._limpiar()
        self.e_usuario.insert(0, vals[1])
        self.cb_rol.set(vals[2])
        self.e_nombre.insert(0, vals[3])
        self.e_id_ref.insert(0, vals[4])

    def _limpiar(self):
        for w in [self.e_usuario, self.e_nombre, self.e_id_ref,
                  self.e_password, self.e_confirmar,
                  self.e_cursos, self.e_est_id, self.e_est_nom]:
            w.delete(0, tk.END)
        self.cb_rol.set("")

    # ── Acciones ──────────────────────────────────────────────────────
    def _crear(self):
        usuario  = self.e_usuario.get().strip()
        nombre   = self.e_nombre.get().strip()
        rol      = self.cb_rol.get().strip()
        pwd      = self.e_password.get()
        confirm  = self.e_confirmar.get()
        id_ref_s = self.e_id_ref.get().strip()

        if not all([usuario, nombre, rol, pwd]):
            messagebox.showwarning("Campos requeridos",
                                   "Usuario, Nombre, Rol y Contraseña son obligatorios.",
                                   parent=self.win)
            return
        if pwd != confirm:
            messagebox.showerror("Error", "Las contraseñas no coinciden.", parent=self.win)
            return
        if len(pwd) < 4:
            messagebox.showwarning("Contraseña débil",
                                   "La contraseña debe tener al menos 4 caracteres.",
                                   parent=self.win)
            return

        cursos_txt = self.e_cursos.get().strip()
        cursos     = [c.strip() for c in cursos_txt.split(",")] if cursos_txt else []
        est_id_s   = self.e_est_id.get().strip()
        est_id     = int(est_id_s) if est_id_s.isdigit() else None
        est_nom    = self.e_est_nom.get().strip() or None
        id_ref     = int(id_ref_s) if id_ref_s.isdigit() else None

        ok = self.db.crear_usuario_sistema(
            usuario=usuario, password=pwd, rol=rol, nombre=nombre,
            id_referencia=id_ref, cursos=cursos,
            estudiante_id=est_id, estudiante_nombre=est_nom
        )
        if ok:
            messagebox.showinfo("✅ Creado",
                                f"Usuario '{usuario}' creado correctamente.",
                                parent=self.win)
            self._limpiar()
            self._cargar_tabla()
        else:
            messagebox.showerror("Error",
                                 f"El usuario '{usuario}' ya existe en el sistema.",
                                 parent=self.win)

    def _cambiar_password(self):
        usuario = self.e_usuario.get().strip()
        pwd     = self.e_password.get()
        confirm = self.e_confirmar.get()
        if not usuario or not pwd:
            messagebox.showwarning("Faltan datos",
                                   "Ingresa el usuario y la nueva contraseña.",
                                   parent=self.win)
            return
        if pwd != confirm:
            messagebox.showerror("Error", "Las contraseñas no coinciden.", parent=self.win)
            return
        if len(pwd) < 4:
            messagebox.showwarning("Contraseña débil",
                                   "Mínimo 4 caracteres.", parent=self.win)
            return
        if messagebox.askyesno("Confirmar",
                               f"¿Cambiar contraseña del usuario '{usuario}'?",
                               parent=self.win):
            ok = self.db.cambiar_password_admin(usuario, pwd)
            if ok:
                messagebox.showinfo("✅ Actualizado",
                                    "Contraseña cambiada correctamente.", parent=self.win)
                self._limpiar()
            else:
                messagebox.showerror("Error",
                                     f"Usuario '{usuario}' no encontrado.", parent=self.win)

    def _activar(self):
        usuario = self.e_usuario.get().strip()
        if not usuario:
            messagebox.showwarning("Falta usuario",
                                   "Selecciona o escribe un usuario.", parent=self.win)
            return
        self.db.activar_usuario(usuario)
        self._cargar_tabla()
        messagebox.showinfo("✅", f"Usuario '{usuario}' activado.", parent=self.win)

    def _desactivar(self):
        usuario = self.e_usuario.get().strip()
        if not usuario:
            messagebox.showwarning("Falta usuario",
                                   "Selecciona o escribe un usuario.", parent=self.win)
            return
        if messagebox.askyesno("Confirmar",
                               f"¿Desactivar '{usuario}'? No podrá iniciar sesión.",
                               parent=self.win):
            self.db.desactivar_usuario(usuario)
            self._cargar_tabla()
            messagebox.showinfo("⛔", f"Usuario '{usuario}' desactivado.", parent=self.win)

    def _eliminar(self):
        usuario = self.e_usuario.get().strip()
        if not usuario:
            messagebox.showwarning("Falta usuario",
                                   "Selecciona o escribe un usuario.", parent=self.win)
            return
        if messagebox.askyesno("⚠️ Confirmar eliminación",
                               f"¿Eliminar PERMANENTEMENTE al usuario '{usuario}'?\n"
                               "Esta acción no se puede deshacer.",
                               parent=self.win):
            ok = self.db.eliminar_usuario_sistema(usuario)
            if ok:
                self._limpiar()
                self._cargar_tabla()
                messagebox.showinfo("🗑️", f"Usuario '{usuario}' eliminado.", parent=self.win)
            else:
                messagebox.showerror("Error",
                                     f"Usuario '{usuario}' no encontrado.", parent=self.win)
