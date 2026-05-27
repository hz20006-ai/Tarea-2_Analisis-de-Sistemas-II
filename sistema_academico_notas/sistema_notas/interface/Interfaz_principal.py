import tkinter as tk
from tkinter import ttk, messagebox

from logica.estudiante    import Estudiante
from logica.docente       import Docente
from logica.administrador import Administrador
from Datos.datos_usuarios import cargar_datos, guardar_datos


# Paleta de colores institucional
COLOR_PRIMARIO   = "#1a3a5c"   # azul oscuro
COLOR_SECUNDARIO = "#2980b9"   # azul medio
COLOR_ACENTO     = "#27ae60"   # verde éxito
COLOR_PELIGRO    = "#c0392b"   # rojo eliminar
COLOR_ADVERTENCIA= "#d35400"   # naranja actualizar
COLOR_NEUTRO     = "#7f8c8d"   # gris salir
COLOR_FONDO      = "#ecf0f1"   # gris claro fondo
COLOR_TEXTO_CLARO= "#ffffff"


class Interfaz_principal:
    

    TIPOS_USUARIO = ["Estudiante", "Docente", "Administrador"]
    ESTADOS       = ["activo", "inactivo", "egresado", "suspendido"]

    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Gestión Académica y Seguimiento Estudiantil")
        self.root.geometry("1200x700")
        self.root.resizable(True, True)
        self.root.configure(bg=COLOR_FONDO)

        self.datos = cargar_datos()   # carga automática al iniciar

        self._crear_encabezado()
        self._crear_widgets()
        self._cargar_tabla()

    # ── Encabezado ────────────────────────────────────────────────────
    def _crear_encabezado(self):
        header = tk.Frame(self.root, bg=COLOR_PRIMARIO, height=60)
        header.pack(fill="x")
        tk.Label(
            header,
            text="🎓  Sistema de Gestión Académica y Seguimiento Estudiantil",
            bg=COLOR_PRIMARIO, fg=COLOR_TEXTO_CLARO,
            font=("Segoe UI", 14, "bold"), pady=15
        ).pack()

    # ── Widgets principales ───────────────────────────────────────────
    def _crear_widgets(self):

        # ── Marco del formulario ──────────────────────────────────────
        frame_form = tk.LabelFrame(
            self.root, text=" 📋 Datos del Usuario ",
            bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
            font=("Segoe UI", 10, "bold"), padx=12, pady=8
        )
        frame_form.pack(fill="x", padx=12, pady=(8, 4))

        # Columna izquierda
        campos_izq = [
            ("ID",           "id"),
            ("Nombre",       "nombre"),
            ("Apellido",     "apellido"),
            ("Tipo Usuario", "tipo"),
            ("Grado / Nivel","grado"),
            ("Matrícula / Código", "matricula"),
        ]

        # Columna derecha
        campos_der = [
            ("Correo Electrónico", "correo"),
            ("Estado",             "estado"),
            ("Nota (0-10)",        "promedio"),
            ("Observación",        "observacion"),
            ("Especialidad / Cursos", "extra"),
        ]

        self.entradas = {}

        for fila, (label, key) in enumerate(campos_izq):
            tk.Label(frame_form, text=label + ":", bg=COLOR_FONDO,
                     fg=COLOR_PRIMARIO, font=("Segoe UI", 9)).grid(
                row=fila, column=0, sticky="e", pady=3, padx=(0, 4))

            if key == "tipo":
                combo = ttk.Combobox(frame_form, values=self.TIPOS_USUARIO,
                                     width=23, state="readonly")
                combo.grid(row=fila, column=1, padx=5, pady=3)
                self.entradas[key] = combo
            else:
                e = tk.Entry(frame_form, width=26, relief="solid", bd=1)
                e.grid(row=fila, column=1, padx=5, pady=3)
                self.entradas[key] = e

        for fila, (label, key) in enumerate(campos_der):
            tk.Label(frame_form, text=label + ":", bg=COLOR_FONDO,
                     fg=COLOR_PRIMARIO, font=("Segoe UI", 9)).grid(
                row=fila, column=2, sticky="e", pady=3, padx=(12, 4))

            if key == "estado":
                combo = ttk.Combobox(frame_form, values=self.ESTADOS,
                                     width=23, state="readonly")
                combo.grid(row=fila, column=3, padx=5, pady=3)
                self.entradas[key] = combo
            else:
                e = tk.Entry(frame_form, width=26, relief="solid", bd=1)
                e.grid(row=fila, column=3, padx=5, pady=3)
                self.entradas[key] = e

        # Historial académico (ancho completo)
        tk.Label(frame_form, text="Historial Académico:", bg=COLOR_FONDO,
                 fg=COLOR_PRIMARIO, font=("Segoe UI", 9)).grid(
            row=6, column=0, sticky="e", pady=3, padx=(0, 4))
        e_hist = tk.Entry(frame_form, width=80, relief="solid", bd=1)
        e_hist.grid(row=6, column=1, columnspan=3, padx=5, pady=3, sticky="ew")
        self.entradas["historial"] = e_hist

        # ── Botones CRUD ──────────────────────────────────────────────
        frame_btn = tk.Frame(self.root, bg=COLOR_FONDO)
        frame_btn.pack(pady=8)

        botones = [
            ("➕  Agregar",    self._agregar,      COLOR_ACENTO),
            ("✏️  Actualizar", self._actualizar,   COLOR_SECUNDARIO),
            ("🗑️  Eliminar",   self._eliminar,     COLOR_PELIGRO),
            ("📊  Generar Reporte", self._generar_reporte, COLOR_ADVERTENCIA),
            ("🚪  Salir",      self.root.quit,     COLOR_NEUTRO),
        ]
        for texto, cmd, color in botones:
            tk.Button(
                frame_btn, text=texto, command=cmd,
                bg=color, fg=COLOR_TEXTO_CLARO,
                font=("Segoe UI", 9, "bold"),
                width=15, padx=6, pady=4,
                relief="flat", cursor="hand2"
            ).pack(side="left", padx=5)

        # ── Tabla de registros ────────────────────────────────────────
        frame_tabla = tk.Frame(self.root, bg=COLOR_FONDO)
        frame_tabla.pack(fill="both", expand=True, padx=12, pady=(0, 8))

        cols = (
            "ID", "Nombre", "Apellido", "Tipo", "Grado",
            "Estado", "Nota", "Correo", "Matrícula/Código"
        )
        style = ttk.Style()
        style.configure("Treeview.Heading",
                        font=("Segoe UI", 9, "bold"),
                        background=COLOR_PRIMARIO,
                        foreground=COLOR_TEXTO_CLARO)
        style.configure("Treeview", font=("Segoe UI", 9), rowheight=24)
        style.map("Treeview", background=[("selected", COLOR_SECUNDARIO)])

        self.tabla = ttk.Treeview(
            frame_tabla, columns=cols, show="headings", height=16
        )

        anchos = [50, 120, 120, 110, 160, 110, 80, 200, 110]
        for col, ancho in zip(cols, anchos):
            self.tabla.heading(col, text=col)
            self.tabla.column(col, width=ancho, anchor="center")

        # Scrollbars
        sb_v = ttk.Scrollbar(frame_tabla, orient="vertical",   command=self.tabla.yview)
        sb_h = ttk.Scrollbar(frame_tabla, orient="horizontal",  command=self.tabla.xview)
        self.tabla.configure(yscrollcommand=sb_v.set, xscrollcommand=sb_h.set)

        self.tabla.grid(row=0, column=0, sticky="nsew")
        sb_v.grid(row=0, column=1, sticky="ns")
        sb_h.grid(row=1, column=0, sticky="ew")
        frame_tabla.grid_rowconfigure(0, weight=1)
        frame_tabla.grid_columnconfigure(0, weight=1)

        self.tabla.bind("<<TreeviewSelect>>", self._seleccionar_fila)

        # Barra de estado
        self.var_status = tk.StringVar(value="Sistema listo.")
        tk.Label(
            self.root, textvariable=self.var_status,
            bg=COLOR_PRIMARIO, fg=COLOR_TEXTO_CLARO,
            font=("Segoe UI", 9), anchor="w", padx=10
        ).pack(fill="x", side="bottom")

    # ── Tabla ─────────────────────────────────────────────────────────
    def _cargar_tabla(self):
        """Recarga la tabla completa desde self.datos."""
        for item in self.tabla.get_children():
            self.tabla.delete(item)

        for u in self.datos:
            costo = u.get("matricula", "N/A")
            self.tabla.insert("", "end", values=(
                u.get("id"),
                u.get("nombre"),
                u.get("apellido"),
                u.get("tipo"),
                u.get("grado"),
                u.get("estado"),
                u.get("promedio"),
                u.get("correo"),
                costo,
            ))
        self.var_status.set(f"Total de registros: {len(self.datos)}")

    def _seleccionar_fila(self, event):
        """Rellena los campos al hacer clic en una fila de la tabla."""
        sel = self.tabla.selection()
        if not sel:
            return
        valores = self.tabla.item(sel[0], "values")
        # Buscar el registro completo en self.datos para rellenar todos los campos
        id_sel = int(valores[0])
        registro = next((u for u in self.datos if u["id"] == id_sel), None)
        if not registro:
            return

        mapping = {
            "id":        str(registro.get("id", "")),
            "nombre":    registro.get("nombre", ""),
            "apellido":  registro.get("apellido", ""),
            "tipo":      registro.get("tipo", ""),
            "grado":     registro.get("grado", ""),
            "matricula": registro.get("matricula", ""),
            "correo":    registro.get("correo", ""),
            "estado":    registro.get("estado", ""),
            "promedio":  str(registro.get("promedio", "")),
            "observacion": registro.get("observacion", ""),
            "extra":     registro.get("extra", ""),
            "historial": registro.get("historial_academico", ""),
        }
        for key, valor in mapping.items():
            widget = self.entradas[key]
            if isinstance(widget, ttk.Combobox):
                widget.set(valor)
            else:
                widget.delete(0, tk.END)
                widget.insert(0, valor)

    # ── CRUD ──────────────────────────────────────────────────────────
    def _leer_entradas(self):
        """Recoge y valida todos los campos del formulario."""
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

        # Validaciones
        if not id_val or not nombre or not tipo:
            raise ValueError("ID, Nombre y Tipo de Usuario son obligatorios.")
        if not id_val.isdigit():
            raise ValueError("El ID debe ser un número entero positivo.")
        if not apellido:
            raise ValueError("El apellido no puede estar vacío.")
        if tipo not in self.TIPOS_USUARIO:
            raise ValueError(f"Tipo inválido. Opciones: {', '.join(self.TIPOS_USUARIO)}")
        if estado not in self.ESTADOS:
            raise ValueError(f"Estado inválido. Opciones: {', '.join(self.ESTADOS)}")

        promedio = float(promedio_s) if promedio_s else 0.0
        if promedio < 0 or promedio > 10:
            raise ValueError("La nota debe estar entre 0 y 10.")

        # Costo interno (se guarda en JSON para uso de lógica, no se muestra en tabla)
        costo_map = {
            "Estudiante":    round(50 + promedio * 5, 2),
            "Docente":       round(400 + promedio * 10, 2),
            "Administrador": round(500 + promedio * 15, 2),
        }
        costo = f"${costo_map.get(tipo, 0):.2f}"

        return {
            "id":                int(id_val),
            "nombre":            nombre,
            "apellido":          apellido,
            "tipo":              tipo,
            "grado":             grado,
            "matricula":         matricula,
            "correo":            correo,
            "estado":            estado,
            "promedio":          promedio,
            "observacion":       observ,
            "extra":             extra,
            "historial_academico": historial,
            "costo_matricula":   costo,
        }

    def _agregar(self):
        """Agrega un nuevo usuario al sistema."""
        try:
            nuevo = self._leer_entradas()
            for u in self.datos:
                if u["id"] == nuevo["id"]:
                    messagebox.showerror("Error", f"Ya existe un usuario con ID {nuevo['id']}.")
                    return
            self.datos.append(nuevo)
            guardar_datos(self.datos)
            self._cargar_tabla()
            self._limpiar_campos()
            messagebox.showinfo("Éxito", f"✅ Usuario '{nuevo['nombre']} {nuevo['apellido']}' registrado correctamente.")
            self.var_status.set(f"Usuario ID {nuevo['id']} agregado exitosamente.")
        except ValueError as e:
            messagebox.showerror("Error de validación", str(e))

    def _actualizar(self):
        """Actualiza los datos del usuario con el ID indicado."""
        try:
            datos_nuevos = self._leer_entradas()
            id_buscar = datos_nuevos["id"]
            for i, u in enumerate(self.datos):
                if u["id"] == id_buscar:
                    self.datos[i] = datos_nuevos
                    guardar_datos(self.datos)
                    self._cargar_tabla()
                    self._limpiar_campos()
                    messagebox.showinfo("Éxito", "✅ Datos actualizados correctamente.")
                    self.var_status.set(f"Usuario ID {id_buscar} actualizado.")
                    return
            messagebox.showwarning("No encontrado", f"No se encontró usuario con ID {id_buscar}.")
        except ValueError as e:
            messagebox.showerror("Error de validación", str(e))

    def _eliminar(self):
        """Elimina el usuario con el ID ingresado."""
        id_s = self.entradas["id"].get().strip()
        if not id_s or not id_s.isdigit():
            messagebox.showerror("Error", "Ingresa un ID válido para eliminar.")
            return
        id_buscar = int(id_s)
        for i, u in enumerate(self.datos):
            if u["id"] == id_buscar:
                confirmar = messagebox.askyesno(
                    "Confirmar eliminación",
                    f"¿Desea eliminar a '{u['nombre']} {u['apellido']}' (ID {id_buscar})?"
                )
                if confirmar:
                    self.datos.pop(i)
                    guardar_datos(self.datos)
                    self._cargar_tabla()
                    self._limpiar_campos()
                    messagebox.showinfo("Éxito", "✅ Usuario eliminado correctamente.")
                    self.var_status.set(f"Usuario ID {id_buscar} eliminado.")
                return
        messagebox.showwarning("No encontrado", f"No se encontró usuario con ID {id_buscar}.")

    def _generar_reporte(self):
        """Genera una ventana de reporte con estadísticas de todos los usuarios."""
        if not self.datos:
            messagebox.showwarning("Sin datos", "No hay registros para generar el reporte.")
            return

        ventana = tk.Toplevel(self.root)
        ventana.title("📊 Reporte del Sistema Académico")
        ventana.geometry("700x520")
        ventana.configure(bg=COLOR_FONDO)
        ventana.grab_set()

        # Encabezado
        tk.Label(
            ventana,
            text="📊  Reporte General del Sistema Académico",
            bg=COLOR_PRIMARIO, fg=COLOR_TEXTO_CLARO,
            font=("Segoe UI", 13, "bold"), pady=12
        ).pack(fill="x")

        # Calcular estadísticas
        total      = len(self.datos)
        tipos      = {}
        estados    = {}
        notas      = []

        for u in self.datos:
            t = u.get("tipo", "Desconocido")
            tipos[t] = tipos.get(t, 0) + 1
            e = u.get("estado", "Desconocido")
            estados[e] = estados.get(e, 0) + 1
            try:
                notas.append(float(u.get("promedio", 0)))
            except (ValueError, TypeError):
                pass

        nota_prom = round(sum(notas) / len(notas), 2) if notas else 0
        nota_max  = max(notas) if notas else 0
        nota_min  = min(notas) if notas else 0

        # Marco de estadísticas generales
        frame_stats = tk.LabelFrame(
            ventana, text=" 📈 Estadísticas Generales ",
            bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
            font=("Segoe UI", 10, "bold"), padx=14, pady=8
        )
        frame_stats.pack(fill="x", padx=14, pady=(10, 4))

        stats = [
            ("Total de registros",  str(total)),
            ("Nota promedio",        f"{nota_prom}  /  10"),
            ("Nota más alta",        f"{nota_max}"),
            ("Nota más baja",        f"{nota_min}"),
        ]
        for i, (label, valor) in enumerate(stats):
            tk.Label(frame_stats, text=label + ":", bg=COLOR_FONDO,
                     fg=COLOR_PRIMARIO, font=("Segoe UI", 9)).grid(
                row=i // 2, column=(i % 2) * 2, sticky="e", padx=(0, 4), pady=3)
            tk.Label(frame_stats, text=valor, bg=COLOR_FONDO,
                     fg=COLOR_SECUNDARIO, font=("Segoe UI", 9, "bold")).grid(
                row=i // 2, column=(i % 2) * 2 + 1, sticky="w", pady=3)

        # Marco tipos y estados
        frame_bottom = tk.Frame(ventana, bg=COLOR_FONDO)
        frame_bottom.pack(fill="x", padx=14, pady=4)

        for titulo, datos_dict in [("👤 Usuarios por Tipo", tipos), ("🔖 Usuarios por Estado", estados)]:
            frame_sec = tk.LabelFrame(
                frame_bottom, text=f" {titulo} ",
                bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
                font=("Segoe UI", 10, "bold"), padx=10, pady=6
            )
            frame_sec.pack(side="left", fill="both", expand=True, padx=(0, 6))
            for k, v in datos_dict.items():
                tk.Label(frame_sec, text=f"  {k}:", bg=COLOR_FONDO,
                         fg=COLOR_PRIMARIO, font=("Segoe UI", 9)).pack(anchor="w")
                tk.Label(frame_sec, text=f"    → {v} usuario(s)", bg=COLOR_FONDO,
                         fg=COLOR_SECUNDARIO, font=("Segoe UI", 9, "bold")).pack(anchor="w")

        # Tabla detallada
        frame_tabla = tk.LabelFrame(
            ventana, text=" 📋 Detalle de Usuarios ",
            bg=COLOR_FONDO, fg=COLOR_PRIMARIO,
            font=("Segoe UI", 10, "bold"), padx=8, pady=6
        )
        frame_tabla.pack(fill="both", expand=True, padx=14, pady=(4, 10))

        cols_rep = ("Nombre", "Apellido", "Tipo", "Estado", "Nota")
        tabla_rep = ttk.Treeview(frame_tabla, columns=cols_rep, show="headings", height=8)
        for col in cols_rep:
            tabla_rep.heading(col, text=col)
            tabla_rep.column(col, width=120, anchor="center")
        for u in self.datos:
            tabla_rep.insert("", "end", values=(
                u.get("nombre"), u.get("apellido"),
                u.get("tipo"), u.get("estado"),
                u.get("promedio", "N/A")
            ))
        sb = ttk.Scrollbar(frame_tabla, orient="vertical", command=tabla_rep.yview)
        tabla_rep.configure(yscrollcommand=sb.set)
        tabla_rep.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        tk.Button(
            ventana, text="✖  Cerrar", command=ventana.destroy,
            bg=COLOR_NEUTRO, fg=COLOR_TEXTO_CLARO,
            font=("Segoe UI", 9, "bold"), width=12,
            relief="flat", cursor="hand2"
        ).pack(pady=(0, 10))

    def _limpiar_campos(self):
        """Limpia todos los campos del formulario."""
        for widget in self.entradas.values():
            if isinstance(widget, ttk.Combobox):
                widget.set("")
            else:
                widget.delete(0, tk.END)
