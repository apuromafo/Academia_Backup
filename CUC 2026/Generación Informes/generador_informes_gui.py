#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generador de Guías de Informes de Pentesting - Modo GUI + CLI
Consolida los 7 scripts originales (002-008) en una única interfaz gráfica
con checklist desplegable por tipo de informe y persistencia de progreso.

Requisitos: Python 3.x + tkinter (estándar en Windows/Linux/macOS)
"""

import sys
import os
import json
import shutil
import argparse
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

# ---------------------------------------------------------------------------
# RUTA DE GUARDADO DEL ESTADO (progreso del checklist)
# ---------------------------------------------------------------------------
STATE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "progreso_informes.json")

# ---------------------------------------------------------------------------
# COLORES Y ESTILOS
# ---------------------------------------------------------------------------
COLORS = {
    "bg": "#f5f7fa",
    "panel": "#ffffff",
    "accent": "#2563eb",
    "accent_hover": "#1d4ed8",
    "text": "#1f2937",
    "muted": "#6b7280",
    "border": "#e5e7eb",
    "check_bg": "#dbeafe",
    "done_bg": "#d1fae5",
}

# ---------------------------------------------------------------------------
# ESTRUCTURA DE DATOS: cada tipo de informe es una "categoría" con secciones,
# y cada sección tiene pasos con comando/descripción.
# ---------------------------------------------------------------------------
GUIDES = {}

GUIDES["defectdojo"] = {
    "titulo": "DefectDojo (Docker)",
    "icono": "\ud83d\udcdd",
    "descripcion": "Despliegue de DefectDojo con Docker Compose (Postgres + Redis).",
    "secciones": [
        {
            "nombre": "Paso 1 - Preparación del Entorno",
            "pasos": [
                {"id": "dd_11", "texto": "Configurar Git para terminaciones de línea LF (necesario para Docker en Windows).",
                 "comando": "git config --global core.autocrlf input\ngit config --global core.eol lf"},
                {"id": "dd_12", "texto": "Clonar el repositorio principal de DefectDojo.",
                 "comando": "git clone https://github.com/DefectDojo/django-DefectDojo.git\ncd django-DefectDojo"},
                {"id": "dd_13", "texto": "Crear el archivo .env usando la configuración 'postgres-redis' y editar DD_ADMIN_PASSWORD.",
                 "comando": "Copy-Item -Path 'docker/environments/postgres-redis.env' -Destination '.env'\n# Editar .env y establecer DD_ADMIN_PASSWORD"},
            ],
        },
        {
            "nombre": "Paso 2 - Construir e Iniciar Servicios",
            "pasos": [
                {"id": "dd_21", "texto": "Construir las imágenes de Docker (puede tardar varios minutos).",
                 "comando": "docker compose --profile postgres-redis build"},
                {"id": "dd_22", "texto": "Iniciar todos los servicios en segundo plano.",
                 "comando": "docker compose --profile postgres-redis up -d"},
            ],
        },
        {
            "nombre": "Paso 3 - Verificación y Acceso",
            "pasos": [
                {"id": "dd_31", "texto": "Verificar que todos los servicios estén 'running'.",
                 "comando": "docker compose ps"},
                {"id": "dd_32", "texto": "Acceder a la aplicación en http://localhost:8080 (usuario: admin). Esperar 30 segundos.",
                 "comando": "# Abrir navegador: http://localhost:8080\n# Usuario: admin"},
                {"id": "dd_33", "texto": "Cambio de contraseña (si se necesita).",
                 "comando": "docker compose exec uwsgi /bin/bash -c 'python manage.py changepassword admin'"},
            ],
        },
    ],
}

GUIDES["latex"] = {
    "titulo": "LaTeX",
    "icono": "\ud83d\udcdd",
    "descripcion": "Guía para generar informes de pentesting de alta calidad con LaTeX.",
    "secciones": [
        {
            "nombre": "Paso 1 - Estructura y Plantilla",
            "pasos": [
                {"id": "ltx_11", "texto": "Seleccionar o crear la plantilla base (.tex) usando la clase 'report'.",
                 "comando": "# Crear mi_informe.tex como archivo principal\n\\documentclass{report}"},
                {"id": "ltx_12", "texto": "Incluir paquetes esenciales: minted, longtable, graphicx. Para minted usar xelatex o lualatex.",
                 "comando": "\\usepackage{minted}\n\\usepackage{longtable}\n\\usepackage{graphicx}"},
            ],
        },
        {
            "nombre": "Paso 2 - Contenido y Automatización",
            "pasos": [
                {"id": "ltx_21", "texto": "Automatizar hallazgos únicos: leer JSON/CSV y generar código LaTeX de tablas de vulnerabilidades.",
                 "comando": "# Flujo: Datos de Escáner -> Script Python -> hallazgos.tex"},
                {"id": "ltx_22", "texto": "Insertar Pruebas de Concepto y evidencia con entorno minted.",
                 "comando": "\\begin{minted}{text}\ncódigo vulnerable o exploit\\end{minted}"},
            ],
        },
        {
            "nombre": "Paso 3 - Compilación y Entrega",
            "pasos": [
                {"id": "ltx_31", "texto": "Compilar el informe con el motor adecuado (xelatex si usa minted).",
                 "comando": "xelatex mi_informe.tex"},
                {"id": "ltx_32", "texto": "Usar Docker o Overleaf para consistencia de compilación entre revisores.",
                 "comando": "# Docker o Overleaf para mismo entorno de compilación"},
            ],
        },
    ],
}

GUIDES["office"] = {
    "titulo": "Office / LibreOffice",
    "icono": "\ud83d\udcc4",
    "descripcion": "Informes de pentesting con Word, LibreOffice Writer o Google Docs.",
    "secciones": [
        {
            "nombre": "Paso 1 - Plantilla Maestra",
            "pasos": [
                {"id": "off_11", "texto": "Crear la plantilla base (.DOTX / .OTT) con portada, encabezados y pie de página.",
                 "comando": "Guardar como plantilla (.DOTX / .OTT)"},
                {"id": "off_12", "texto": "Definir estilos clave: Título 1, Título 2, Bloque de Código (fuente monoespaciada).",
                 "comando": "Estilos: Título 1, Título 2, Bloque de Código"},
                {"id": "off_13", "texto": "Configurar Tabla de Contenido automática (no escribir manualmente).",
                 "comando": "Referencias -> Tabla de Contenido (automática)"},
            ],
        },
        {
            "nombre": "Paso 2 - Contenido y Evidencia",
            "pasos": [
                {"id": "off_21", "texto": "Estructurar reporte de hallazgos con estilos consistentes (ID, Criticidad, Impacto, Remedio).",
                 "comando": "Usar tablas para detalles de vulnerabilidades"},
                {"id": "off_22", "texto": "Insertar capturas y usar 'Insertar Título' (Caption) para numerar figuras automáticamente.",
                 "comando": "Referencias -> Insertar Título (Figura 1, Figura 2...)"},
                {"id": "off_23", "texto": "Integración de datos opcional con Macros o Combinación de Correspondencia desde CSV.",
                 "comando": "Macros o Combinación de Correspondencia (Merge Field)"},
            ],
        },
        {
            "nombre": "Paso 3 - Revisión y Generación Final",
            "pasos": [
                {"id": "off_31", "texto": "Actualizar todos los campos (TDC, números de página, referencias) antes de exportar.",
                 "comando": "Ctrl+A -> F9 (actualizar campos)"},
                {"id": "off_32", "texto": "Exportar a PDF para mantener el formato intacto en todos los dispositivos.",
                 "comando": "Archivo -> Exportar -> Crear documento PDF/XPS"},
            ],
        },
    ],
}

GUIDES["markdown"] = {
    "titulo": "Markdown / Obsidian",
    "icono": "\u269b",
    "descripcion": "Informes rápidos con Markdown, Obsidian y conversión final con Pandoc.",
    "secciones": [
        {
            "nombre": "Paso 1 - Estructura y Sintaxis",
            "pasos": [
                {"id": "md_11", "texto": "Definir jerarquía de encabezados (#, ##, ###) consistente para el Índice final.",
                 "comando": "# Título Principal\n## Sección\n### Hallazgo"},
                {"id": "md_12", "texto": "Usar bloques de código con resaltado de sintaxis para comandos o código vulnerable.",
                 "comando": "```lenguaje\n...código...\n```"},
                {"id": "md_13", "texto": "Insertar imágenes guardadas en subcarpeta /assets y enlazadas desde el .md.",
                 "comando": "![Pie de Imagen](./assets/captura.png)"},
            ],
        },
        {
            "nombre": "Paso 2 - Gestión y Colaboración",
            "pasos": [
                {"id": "md_21", "texto": "Previsualizar en Obsidian antes de conversión; Markdown es estricto con saltos de línea.",
                 "comando": "Obsidian -> Previsualizar .md"},
                {"id": "md_22", "texto": "Almacenar en GitHub/GitLab para historial, backups y colaboración controlada.",
                 "comando": "git add . && git commit -m 'hallazgos' && git push"},
            ],
        },
        {
            "nombre": "Paso 3 - Conversión y Entrega",
            "pasos": [
                {"id": "md_31", "texto": "Compilar a PDF o DOCX con Pandoc aplicando plantilla profesional.",
                 "comando": "pandoc mi_informe.md -o informe_final.pdf\npandoc mi_informe.md -o informe_final.docx"},
            ],
        },
    ],
}

GUIDES["blackstone"] = {
    "titulo": "BlackStone",
    "icono": "\ud83d\udcc6",
    "descripcion": "Instalación y uso de BlackStone con Docker Compose para generación de informes.",
    "secciones": [
        {
            "nombre": "Fase 1 - Instalación",
            "pasos": [
                {"id": "bs_11", "texto": "Clonar el repositorio de BlackStone (requiere Git instalado).",
                 "comando": "git clone https://github.com/micro-joan/BlackStone"},
                {"id": "bs_12", "texto": "Acceder al directorio clonado.",
                 "comando": "cd BlackStone"},
                {"id": "bs_13", "texto": "Levantar contenedores con Docker Compose en segundo plano.",
                 "comando": "docker-compose up -d"},
                {"id": "bs_14", "texto": "Acceder a la instancia (http://localhost:8080 o similar). Usuario: blackstone / Contraseña: blackstone.",
                 "comando": "# Navegador: http://localhost:8080\n# Usuario: blackstone | Clave: blackstone"},
            ],
        },
        {
            "nombre": "Fase 2 - Uso y Generación de Informes",
            "pasos": [
                {"id": "bs_21", "texto": "Configurar tokens API de Hunter.io y haveibeenpwned.com en Configuración del Perfil.",
                 "comando": "Perfil -> Tokens API (Hunter.io, haveibeenpwned.com)"},
                {"id": "bs_22", "texto": "Registrar cliente auditado y recopilar información pública (subdominios, correos, contraseñas expuestas).",
                 "comando": "Registrar cliente + página web en BlackStone"},
                {"id": "bs_23", "texto": "Crear nuevo informe: Fecha, Nombre y Empresa a auditar.",
                 "comando": "Crear informe -> Fecha, Nombre, Empresa"},
                {"id": "bs_24", "texto": "Editar informe y seleccionar vulnerabilidades que aparecerán en el reporte.",
                 "comando": "Editar -> Seleccionar vulnerabilidades"},
                {"id": "bs_25", "texto": "Generar vista previa con 'overview report', guardar como .mht y editar en Word.",
                 "comando": "overview report -> guardar .mht -> abrir en Word"},
            ],
        },
    ],
}

GUIDES["sysreptor"] = {
    "titulo": "SysReptor",
    "icono": "\u2699",
    "descripcion": "Plataforma centralizada para gestión de hallazgos y exportación automática de informes.",
    "secciones": [
        {
            "nombre": "Paso 1 - Configuración Inicial y Plantillas",
            "pasos": [
                {"id": "sy_11", "texto": "Desplegar y acceder a la instancia (self-hosted o servicio).",
                 "comando": "Acceso a instancia SysReptor"},
                {"id": "sy_12", "texto": "Cargar y diseñar plantillas personalizadas (DOCX/LaTeX) con logo y estructura.",
                 "comando": "Cargar plantillas DOCX/LaTeX personalizadas"},
            ],
        },
        {
            "nombre": "Paso 2 - Gestión de Hallazgos y Evidencia",
            "pasos": [
                {"id": "sy_21", "texto": "Crear proyecto de pentesting y asignar roles/permisos a los testers.",
                 "comando": "Crear proyecto + asignar roles"},
                {"id": "sy_22", "texto": "Añadir hallazgos desde la Base de Conocimiento (no re-escribir desde cero). Editar solo PoC, activo y detalles del caso.",
                 "comando": "Añadir Hallazgo desde KB -> editar PoC, IP/Host, detalles"},
                {"id": "sy_23", "texto": "Adjuntar evidencia (capturas, logs) y ligar cada una al hallazgo correcto.",
                 "comando": "Subir evidencia -> ligar al hallazgo"},
            ],
        },
        {
            "nombre": "Paso 3 - Exportación, QC y Cierre",
            "pasos": [
                {"id": "sy_31", "texto": "Elegir plantilla (Informe Técnico / Resumen Ejecutivo) y generar PDF/DOCX.",
                 "comando": "Generate Report -> PDF/DOCX"},
                {"id": "sy_32", "texto": "Control de Calidad: revisar formatos, numeración, imágenes y datos del cliente.",
                 "comando": "Revisión final del documento exportado"},
            ],
        },
    ],
}

GUIDES["scanner"] = {
    "titulo": "Desde Escáneres",
    "icono": "\ud83d\udcdd",
    "descripcion": "Exportar datos de Nessus, Burp, OpenVAS, ZAP y consolidar en informe final.",
    "secciones": [
        {
            "nombre": "Fase 1 - Extracción de Hallazgos",
            "pasos": [
                {"id": "sc_11", "texto": "Exportar de Nessus/OpenVAS a XML o CSV (ID, descripción, severidad CVSS, recomendación).",
                 "comando": "Nessus/OpenVAS -> Exportar XML o CSV"},
                {"id": "sc_12", "texto": "Exportar de Burp Suite Pro: Generate HTML/XML report (XSS, SQLi, parámetros afectados).",
                 "comando": "Burp -> Generate HTML/XML Report"},
                {"id": "sc_13", "texto": "Exportar de OWASP ZAP: Report en HTML, XML, JSON o Markdown.",
                 "comando": "ZAP -> Report (HTML/XML/JSON/MD)"},
                {"id": "sc_14", "texto": "Documentar evidencia manual (capturas, logs, hashes) de Metasploit/Nmap/manuales.",
                 "comando": "Guardar .png, .txt, .log como evidencia"},
            ],
        },
        {
            "nombre": "Fase 2 - Procesamiento y Consolidación",
            "pasos": [
                {"id": "sc_21", "texto": "Importar archivos brutos a plataforma de reporte (Dradis, PWNDoc o script Python).",
                 "comando": "python parse_nessus.py -input report.nessus -output findings.json"},
                {"id": "sc_22", "texto": "Normalizar hallazgos: eliminar falsos positivos y ajustar severidad según contexto del cliente.",
                 "comando": "Revisar en Dradis/PWNDoc -> ajustar severidad"},
            ],
        },
        {
            "nombre": "Fase 3 - Generación Final",
            "pasos": [
                {"id": "sc_31", "texto": "Aplicar plantilla de informe (.docx, .pdf, .tex) sobre la base de datos limpia.",
                 "comando": "Insertar datos en plantilla -> generar documento"},
            ],
        },
    ],
}

# ---------------------------------------------------------------------------
# PERSISTENCIA DE ESTADO (progreso del checklist)
# ---------------------------------------------------------------------------
def load_state():
    """Carga el progreso. Retorna {'steps': {id: bool}, 'notes': {id: str}}."""
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            # Retrocompatibilidad con formato antiguo {id: bool}
            if isinstance(data, dict) and all(isinstance(v, bool) for v in data.values()):
                return {"steps": data, "notes": {}}
            return {
                "steps": data.get("steps", {}),
                "notes": data.get("notes", {}),
            }
        except (json.JSONDecodeError, OSError):
            return {"steps": {}, "notes": {}}
    return {"steps": {}, "notes": {}}

def save_state(state):
    """Guarda pasos y notas en JSON."""
    try:
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2, ensure_ascii=False)
    except OSError as e:
        print(f"No se pudo guardar el estado: {e}")

def export_checklist_md(state, output_path=None):
    """Exporta el checklist completado a Markdown, incluyendo notas."""
    steps = state.get("steps", {})
    notes = state.get("notes", {})
    lines = ["# Checklist de Informes de Pentesting", "", "Estado del progreso:", ""]
    total = 0
    done = 0
    for key, guide in GUIDES.items():
        lines.append(f"## {guide['icono']} {guide['titulo']}")
        lines.append(f"{guide['descripcion']}")
        lines.append("")
        for sec in guide["secciones"]:
            lines.append(f"### {sec['nombre']}")
            for p in sec["pasos"]:
                total += 1
                hecho = steps.get(p["id"], False)
                mark = "[x]" if hecho else "[ ]"
                if hecho:
                    done += 1
                linea = f"- {mark} {p['texto']}"
                nota = notes.get(p["id"], "").strip()
                if nota:
                    linea += f"  *Nota: {nota}*"
                lines.append(linea)
            lines.append("")
    lines.append(f"**Progreso:** {done}/{total} pasos completados")
    content = "\n".join(lines)
    if output_path:
        try:
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(content)
            return output_path
        except OSError as e:
            return f"Error al exportar: {e}"
    return content

def modo_cli():
    """Ejecuta el script en modo consola (CLI) sin GUI."""
    print("\n" + "=" * 60)
    print(" MODO CLI - Guías de Informes de Pentesting")
    print("=" * 60)
    print("\nTipos disponibles:")
    keys = list(GUIDES.keys())
    for i, k in enumerate(keys, 1):
        g = GUIDES[k]
        titulo_cli = g["titulo"].encode("ascii", "ignore").decode("ascii") or g["titulo"]
        print(f"  {i}. {titulo_cli} - {g['descripcion']}")
    print("  0. Salir")
    sel = input("\nSeleccione un tipo (número): ").strip()
    if not sel.isdigit() or int(sel) < 0 or int(sel) > len(keys):
        print("Opción inválida.")
        return
    if int(sel) == 0:
        return
    key = keys[int(sel) - 1]
    guide = GUIDES[key]
    print(f"\n{'=' * 60}")
    titulo_cli = guide["titulo"].encode("ascii", "ignore").decode("ascii") or guide["titulo"]
    print(f" {titulo_cli.upper()}")
    print(f" {guide['descripcion']}")
    print("=" * 60)
    for sec in guide["secciones"]:
        print(f"\n--- {sec['nombre']} ---")
        for p in sec["pasos"]:
            print(f"  [ ] {p['texto']}")
            if p.get("comando"):
                print(f"      $ {p['comando'].replace(chr(10), chr(10) + '      ')}")
    print("\nFin de la guía CLI.")

# ---------------------------------------------------------------------------
# WIDGETS DE LA GUI
# ---------------------------------------------------------------------------
class ChecklistItem(tk.Frame):
    """Un paso individual con checkbox, texto y comando copiable."""
    def __init__(self, parent, paso, var, on_change, state, **kwargs):
        super().__init__(parent, bg=COLORS["panel"], **kwargs)
        self.paso = paso
        self.on_change = on_change
        self.state = state
        self.configure(highlightbackground=COLORS["border"],
                       highlightthickness=1,
                       bd=0)
        self.pack(fill="x", padx=6, pady=2)

        self.chk = tk.Checkbutton(
            self,
            variable=var,
            bg=COLORS["panel"],
            activebackground=COLORS["panel"],
            selectcolor=COLORS["check_bg"],
            command=self._toggle,
            highlightthickness=0,
            bd=0,
        )
        self.chk.pack(side="left", padx=(8, 6))

        self.lbl = tk.Label(
            self,
            text=paso["texto"],
            bg=COLORS["panel"],
            fg=COLORS["text"],
            font=("Segoe UI", 10),
            anchor="w",
            justify="left",
            wraplength=620,
        )
        self.lbl.pack(side="left", fill="x", expand=True, padx=(0, 6))

        self.btn_cmd = tk.Button(
            self,
            text="Comando",
            bg=COLORS["accent"],
            fg="white",
            activebackground=COLORS["accent_hover"],
            activeforeground="white",
            bd=0,
            padx=8,
            pady=2,
            cursor="hand2",
            command=self._copiar_comando,
        )
        self.btn_cmd.pack(side="right", padx=4)

        # Campo de nota personal por paso
        self.nota_var = tk.StringVar(value=state.get("notes", {}).get(paso["id"], ""))
        self.ent_nota = tk.Entry(
            self,
            textvariable=self.nota_var,
            bg="white",
            fg=COLORS["text"],
            font=("Segoe UI", 9),
            width=26,
            relief="solid",
            bd=1,
        )
        self.ent_nota.pack(side="right", padx=4)
        self.ent_nota.bind("<FocusOut>", lambda e: self._guardar_nota())

        self.btn_guardar_nota = tk.Button(
            self,
            text="💾",
            bg=COLORS["panel"],
            fg=COLORS["muted"],
            activebackground=COLORS["accent_hover"],
            activeforeground="white",
            bd=0,
            padx=4,
            pady=1,
            cursor="hand2",
            command=self._guardar_nota,
        )
        self.btn_guardar_nota.pack(side="right", padx=2)

        self._aplicar_estado(var.get())

    def _guardar_nota(self):
        self.state.setdefault("notes", {})[self.paso["id"]] = self.nota_var.get().strip()
        save_state(self.state)
        self.btn_guardar_nota.config(fg=COLORS["accent"])
        self.after(800, lambda: self.btn_guardar_nota.config(fg=COLORS["muted"]))

    def _toggle(self):
        self._aplicar_estado(self.var_get())
        if self.on_change:
            self.on_change(self.paso["id"], self.var_get())

    def var_get(self):
        return bool(self.chk.instate(["selected"]))

    def _aplicar_estado(self, done):
        if done:
            self.lbl.config(fg=COLORS["muted"], font=("Segoe UI", 10, "overstrike"))
            self.chk.config(bg=COLORS["done_bg"])
            self.configure(bg=COLORS["done_bg"])
            self.lbl.configure(bg=COLORS["done_bg"])
        else:
            self.lbl.config(fg=COLORS["text"], font=("Segoe UI", 10))
            self.chk.config(bg=COLORS["panel"])
            self.configure(bg=COLORS["panel"])
            self.lbl.configure(bg=COLORS["panel"])

    def _copiar_comando(self):
        cmd = self.paso.get("comando", "")
        if cmd:
            self.clipboard_clear()
            self.clipboard_append(cmd)
            self.btn_cmd.config(text="¡Copiado!")
            self.after(1200, lambda: self.btn_cmd.config(text="Comando"))

class SectionFrame(tk.Frame):
    """Sección colapsable (desplegable) con título y lista de pasos."""
    def __init__(self, parent, nombre, pasos, state, on_change, **kwargs):
        super().__init__(parent, bg=COLORS["bg"], **kwargs)
        self.nombre = nombre
        self.pasos = pasos
        self.state = state
        self.on_change = on_change
        self.expanded = tk.BooleanVar(value=True)
        self.pack(fill="x", padx=4, pady=4)

        self.header = tk.Frame(self, bg=COLORS["panel"], cursor="hand2")
        self.header.pack(fill="x")
        self.header.bind("<Button-1>", lambda e: self.toggle())

        self.btn_toggle = tk.Label(
            self.header,
            text="▼ ",
            bg=COLORS["panel"],
            fg=COLORS["accent"],
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
        )
        self.btn_toggle.pack(side="left", padx=8, pady=6)

        self.lbl_tit = tk.Label(
            self.header,
            text=nombre,
            bg=COLORS["panel"],
            fg=COLORS["text"],
            font=("Segoe UI", 11, "bold"),
            cursor="hand2",
        )
        self.lbl_tit.pack(side="left", padx=4, pady=6)

        self.lbl_prog = tk.Label(
            self.header,
            text="",
            bg=COLORS["panel"],
            fg=COLORS["muted"],
            font=("Segoe UI", 9),
        )
        self.lbl_prog.pack(side="right", padx=8, pady=6)

        self.body = tk.Frame(self, bg=COLORS["panel"])
        self.items = []
        for p in pasos:
            var = tk.BooleanVar(value=state.get("steps", {}).get(p["id"], False))
            # guardar referencia para poder leerla después
            var.paso_id = p["id"]
            item = ChecklistItem(self.body, p, var, self._on_item_change, self.state)
            item.pack(fill="x")
            self.items.append((p["id"], var, item))

        self._actualizar_progreso()
        self._aplicar_colapso()

    def _on_item_change(self, paso_id, valor):
        self.state.setdefault("steps", {})[paso_id] = valor
        save_state(self.state)
        self._actualizar_progreso()

    def _actualizar_progreso(self):
        total = len(self.items)
        hechos = sum(1 for _, var, _ in self.items if var.get())
        self.lbl_prog.config(text=f"{hechos}/{total}")
        if total > 0 and hechos == total:
            self.header.config(bg=COLORS["done_bg"])
            self.lbl_tit.config(bg=COLORS["done_bg"])
            self.btn_toggle.config(bg=COLORS["done_bg"])
        else:
            self.header.config(bg=COLORS["panel"])
            self.lbl_tit.config(bg=COLORS["panel"])
            self.btn_toggle.config(bg=COLORS["panel"])

    def _aplicar_colapso(self):
        if self.expanded.get():
            self.body.pack(fill="x", padx=(20, 0), pady=(0, 4))
            self.btn_toggle.config(text="▼ ")
        else:
            self.body.pack_forget()
            self.btn_toggle.config(text="▶ ")

    def toggle(self):
        self.expanded.set(not self.expanded.get())
        self._aplicar_colapso()

# ---------------------------------------------------------------------------
# APLICACIÓN PRINCIPAL
# ---------------------------------------------------------------------------
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Generador de Informes de Pentesting - GUI")
        self.geometry("1000x700")
        self.configure(bg=COLORS["bg"])
        self.state = load_state()

        self._construir_ui()

    def _construir_ui(self):
        # Barra superior
        top = tk.Frame(self, bg=COLORS["panel"], height=56)
        top.pack(side="top", fill="x")
        top.pack_propagate(False)

        lbl_title = tk.Label(
            top,
            text="\ud83d\udccb Guías de Informes de Pentesting",
            bg=COLORS["panel"],
            fg=COLORS["text"],
            font=("Segoe UI", 13, "bold"),
        )
        lbl_title.pack(side="left", padx=16, pady=14)

        self.prog_frame = tk.Frame(top, bg=COLORS["panel"])
        self.prog_frame.pack(side="left", padx=20, pady=10)
        self.lbl_progreso_global = tk.Label(
            self.prog_frame,
            text="Progreso: 0%",
            bg=COLORS["panel"],
            fg=COLORS["muted"],
            font=("Segoe UI", 9, "bold"),
        )
        self.lbl_progreso_global.pack()
        self.bar_progreso = ttk.Progressbar(
            self.prog_frame,
            orient="horizontal",
            length=180,
            mode="determinate",
        )
        self.bar_progreso.pack()

        btn_export = tk.Button(
            top,
            text="Exportar Checklist (MD)",
            bg=COLORS["accent"],
            fg="white",
            activebackground=COLORS["accent_hover"],
            activeforeground="white",
            bd=0,
            padx=12,
            pady=6,
            cursor="hand2",
            command=self._exportar,
        )
        btn_export.pack(side="right", padx=16, pady=10)

        btn_reset = tk.Button(
            top,
            text="Reiniciar Progreso",
            bg="#ef4444",
            fg="white",
            activebackground="#dc2626",
            activeforeground="white",
            bd=0,
            padx=12,
            pady=6,
            cursor="hand2",
            command=self._reiniciar,
        )
        btn_reset.pack(side="right", padx=(0, 8), pady=10)

        # ---- Panel de requisitos del sistema ----
        req_frame = tk.Frame(top, bg=COLORS["panel"])
        req_frame.pack(side="right", padx=(0, 16), pady=10)

        tk.Label(
            req_frame,
            text="Requisitos:",
            bg=COLORS["panel"],
            fg=COLORS["muted"],
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="e")

        self.req_labels = {}
        for nombre, cmd in [("Git", "git"), ("Docker", "docker"), ("Pandoc", "pandoc"), ("docker-compose", "docker-compose")]:
            fila = tk.Frame(req_frame, bg=COLORS["panel"])
            fila.pack(anchor="e")
            ok = shutil.which(cmd) is not None
            lbl = tk.Label(
                fila,
                text=f"{'✅' if ok else '❌'}  {nombre}",
                bg=COLORS["panel"],
                fg=COLORS["text"] if ok else "#ef4444",
                font=("Segoe UI", 9),
            )
            lbl.pack(side="left")
            self.req_labels[cmd] = lbl

        btn_refresh_req = tk.Button(
            req_frame,
            text="🔄",
            bg=COLORS["panel"],
            fg=COLORS["muted"],
            activebackground=COLORS["accent_hover"],
            activeforeground="white",
            bd=0,
            padx=4,
            pady=2,
            cursor="hand2",
            command=self._refrescar_requisitos,
        )
        btn_refresh_req.pack(anchor="e", pady=(2, 0))

        # Contenedor con pestañas
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=8, pady=8)

        self.seccion_frames = {}
        for key, guide in GUIDES.items():
            tab = tk.Frame(self.notebook, bg=COLORS["bg"])
            self.notebook.add(tab, text=f"{guide['icono']}  {guide['titulo']}")

            canvas = tk.Canvas(tab, bg=COLORS["bg"], highlightthickness=0)
            scrollbar = ttk.Scrollbar(tab, orient="vertical", command=canvas.yview)
            scroll_frame = tk.Frame(canvas, bg=COLORS["bg"])

            scroll_frame.bind(
                "<Configure>",
                lambda e, c=canvas: c.configure(scrollregion=c.bbox("all")),
            )
            canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)

            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")

            # Descripción de la guía
            lbl_desc = tk.Label(
                scroll_frame,
                text=guide["descripcion"],
                bg=COLORS["bg"],
                fg=COLORS["muted"],
                font=("Segoe UI", 10, "italic"),
                anchor="w",
                justify="left",
            )
            lbl_desc.pack(fill="x", padx=12, pady=(10, 4))

            separador = tk.Frame(scroll_frame, bg=COLORS["border"], height=1)
            separador.pack(fill="x", padx=12, pady=(0, 8))

            # Secciones desplegables
            for sec in guide["secciones"]:
                sf = SectionFrame(
                    scroll_frame,
                    sec["nombre"],
                    sec["pasos"],
                    self.state,
                    self._on_change,
                )
                sf.pack(fill="x", padx=12, pady=4)
                self.seccion_frames[sec["nombre"]] = sf

        self._actualizar_progreso_global()

    def _on_change(self, paso_id, valor):
        self.state.setdefault("steps", {})[paso_id] = valor
        save_state(self.state)
        self._actualizar_progreso_global()

    def _exportar(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".md",
            filetypes=[("Markdown", "*.md"), ("Texto", "*.txt")],
            title="Guardar checklist como",
        )
        if path:
            resultado = export_checklist_md(self.state, path)
            if path in str(resultado):
                messagebox.showinfo("Exportado", f"Checklist guardado en:\n{path}")
            else:
                messagebox.showerror("Error", resultado)

    def _reiniciar(self):
        if messagebox.askyesno("Reiniciar", "¿Borrar todo el progreso del checklist?"):
            self.state = {}
            save_state({})
            for sf in self.seccion_frames.values():
                for _, var, _ in sf.items:
                    var.set(False)
            messagebox.showinfo("Reiniciado", "El progreso se ha restablecido.")

    def _actualizar_progreso_global(self):
        """Calcula y muestra el porcentaje total de pasos completados."""
        steps = self.state.get("steps", {})
        total = 0
        hechos = 0
        for guide in GUIDES.values():
            for sec in guide["secciones"]:
                for p in sec["pasos"]:
                    total += 1
                    if steps.get(p["id"]):
                        hechos += 1
        pct = int((hechos / total) * 100) if total else 0
        self.bar_progreso["value"] = pct
        self.lbl_progreso_global.config(text=f"Progreso: {pct}%  ({hechos}/{total})")

    def _validar_requisitos(self):
        """Devuelve dict {comando: bool} indicando qué herramientas están en el PATH."""
        return {
            "git": shutil.which("git") is not None,
            "docker": shutil.which("docker") is not None,
            "pandoc": shutil.which("pandoc") is not None,
            "docker-compose": shutil.which("docker-compose") is not None,
        }

    def _refrescar_requisitos(self):
        """Actualiza los iconos ✅/❌ del panel de requisitos."""
        res = self._validar_requisitos()
        for cmd, lbl in self.req_labels.items():
            ok = res.get(cmd, False)
            lbl.config(text=f"{'✅' if ok else '❌'}  {cmd}",
                       fg=COLORS["text"] if ok else "#ef4444")
        # Mensaje resumido
        faltantes = [c for c, ok in res.items() if not ok]
        if faltantes:
            messagebox.showwarning(
                "Requisitos faltantes",
                "No se encontraron en el PATH:\n" + "\n".join(faltantes)
                + "\n\nInstálalos antes de seguir las guías que los requieran."
            )
        else:
            messagebox.showinfo("Requisitos", "Todas las herramientas están instaladas.")

# ---------------------------------------------------------------------------
# PUNTO DE ENTRADA
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Guías de informes de pentesting (GUI + CLI)")
    parser.add_argument("--cli", action="store_true", help="Ejecutar en modo consola (sin GUI)")
    args = parser.parse_args()

    if args.cli:
        modo_cli()
    else:
        app = App()
        app.mainloop()

print("PARTE 5 CREADA: aplicación GUI y punto de entrada. ARCHIVO COMPLETO.")

