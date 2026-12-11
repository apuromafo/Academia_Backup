#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generador de contraseñas seguras con interfaz gráfica (Tkinter).

Requisitos fijos (siempre visibles):
  - 8 caracteres totales
  - Al menos 1 mayúscula (A-Z)
  - Al menos 1 minúscula (a-z)
  - Al menos 1 número (0-9)
"""

import random
import string
import tkinter as tk
from tkinter import ttk, messagebox


def generar_contrasena(longitud: int = 8, incluir_simbolos: bool = False) -> str:
    """Genera una contraseña que cumple los requisitos mínimos."""
    if longitud < 3:
        raise ValueError("La longitud mínima debe ser 3.")

    mayusculas = string.ascii_uppercase
    minusculas = string.ascii_lowercase
    digitos = string.digits
    simbolos = string.punctuation if incluir_simbolos else ""

    obligatorios = [
        random.choice(mayusculas),
        random.choice(minusculas),
        random.choice(digitos),
    ]

    pool = mayusculas + minusculas + digitos + simbolos
    restantes = [random.choice(pool) for _ in range(longitud - len(obligatorios))]

    contrasena_lista = obligatorios + restantes
    random.shuffle(contrasena_lista)

    return "".join(contrasena_lista)


class GeneradorApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Generador de Contraseñas")
        self.root.geometry("470x420")
        self.root.resizable(False, False)

        self._construir_interfaz()
        self._generar()

    def _construir_interfaz(self):
        container = ttk.Frame(self.root, padding="15 15 15 15")
        container.pack(fill=tk.BOTH, expand=True)

        # Título
        lbl_titulo = ttk.Label(
            container,
            text="🔐 Generador de Contraseñas Seguras",
            font=("Segoe UI", 15, "bold"),
        )
        lbl_titulo.pack(pady=(0, 12))

        # -------- Configuración --------
        frame_cfg = ttk.LabelFrame(container, text="Configuración", padding="10 10 10 10")
        frame_cfg.pack(fill=tk.X, pady=(0, 12))

        # Longitud
        fila_long = ttk.Frame(frame_cfg)
        fila_long.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(fila_long, text="Longitud:").pack(side=tk.LEFT)
        self.var_longitud = tk.IntVar(value=8)
        spin_longitud = ttk.Spinbox(
            fila_long,
            from_=3,
            to=64,
            textvariable=self.var_longitud,
            width=6,
            command=self._validar_longitud,
        )
        spin_longitud.pack(side=tk.LEFT, padx=(8, 0))

        # Símbolos
        self.var_simbolos = tk.BooleanVar(value=False)
        chk_simbolos = ttk.Checkbutton(
            frame_cfg,
            text="Incluir símbolos (!@#$%^&* etc.)",
            variable=self.var_simbolos,
        )
        chk_simbolos.pack(anchor=tk.W)

        # -------- Contraseña --------
        frame_pwd = ttk.LabelFrame(container, text="Contraseña generada", padding="10 10 10 10")
        frame_pwd.pack(fill=tk.X, pady=(0, 12))

        self.entry_pwd = ttk.Entry(
            frame_pwd,
            font=("Consolas", 13),
            justify="center",
            state="readonly",
        )
        self.entry_pwd.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))

        btn_copiar = ttk.Button(
            frame_pwd,
            text="Copiar",
            command=self._copiar_portapapeles,
            width=10,
        )
        btn_copiar.pack(side=tk.RIGHT)

        # Botón generar
        btn_generar = ttk.Button(
            container,
            text="Generar nueva contraseña",
            command=self._generar,
        )
        btn_generar.pack(pady=(0, 12))

        # -------- Requisitos (siempre visibles) --------
        frame_req = ttk.LabelFrame(
            container,
            text="Requisitos (siempre se cumplen)",
            padding="10 10 10 10",
        )
        frame_req.pack(fill=tk.BOTH, expand=True)

        self.lbl_req_titulo = ttk.Label(
            frame_req,
            text="La contraseña siempre incluirá:",
            font=("Segoe UI", 10, "italic"),
        )
        self.lbl_req_titulo.pack(anchor=tk.W, pady=(0, 6))

        self.items_req = {}

        self._agregar_item_req(frame_req, "mayus", "□ Al menos 1 mayúscula (A-Z)")
        self._agregar_item_req(frame_req, "minus", "□ Al menos 1 minúscula (a-z)")
        self._agregar_item_req(frame_req, "num", "□ Al menos 1 número (0-9)")
        self._agregar_item_req(frame_req, "long", "□ Longitud mínima (8 caracteres)")

    def _agregar_item_req(self, parent, clave, texto):
        lbl = ttk.Label(parent, text=texto)
        lbl.pack(anchor=tk.W, pady=2)
        self.items_req[clave] = lbl

    def _validar_longitud(self):
        try:
            val = self.var_longitud.get()
            if val < 3:
                self.var_longitud.set(3)
        except tk.TclError:
            self.var_longitud.set(8)

    def _generar(self):
        longitud = self.var_longitud.get()
        incluir_simbolos = self.var_simbolos.get()

        if longitud < 3:
            messagebox.showerror("Error", "La longitud mínima es 3 caracteres.")
            self.var_longitud.set(8)
            longitud = 8

        try:
            pwd = generar_contrasena(longitud, incluir_simbolos)
        except ValueError as e:
            messagebox.showerror("Error", str(e))
            return

        self.entry_pwd.config(state="normal")
        self.entry_pwd.delete(0, tk.END)
        self.entry_pwd.insert(0, pwd)
        self.entry_pwd.config(state="readonly")

        self._actualizar_requisitos(pwd, longitud)

    def _actualizar_requisitos(self, pwd: str, longitud: int):
        tiene_mayus = any(c in string.ascii_uppercase for c in pwd)
        tiene_minus = any(c in string.ascii_lowercase for c in pwd)
        tiene_num = any(c in string.digits for c in pwd)
        cumple_long = longitud >= 8

        self._set_estado(self.items_req["mayus"], tiene_mayus, "✅ Al menos 1 mayúscula (A-Z)", "❌ Al menos 1 mayúscula (A-Z)")
        self._set_estado(self.items_req["minus"], tiene_minus, "✅ Al menos 1 minúscula (a-z)", "❌ Al menos 1 minúscula (a-z)")
        self._set_estado(self.items_req["num"], tiene_num, "✅ Al menos 1 número (0-9)", "❌ Al menos 1 número (0-9)")
        self._set_estado(self.items_req["long"], cumple_long, "✅ Longitud mínima (8 caracteres)", "❌ Longitud mínima (8 caracteres)")

    def _set_estado(self, lbl: ttk.Label, ok: bool, texto_ok: str, texto_mal: str):
        if ok:
            lbl.config(text=texto_ok, foreground="green")
        else:
            lbl.config(text=texto_mal, foreground="red")

    def _copiar_portapapeles(self):
        pwd = self.entry_pwd.get()
        if not pwd:
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(pwd)
        self.root.update()
        messagebox.showinfo("Copiado", "Contraseña copiada al portapapeles.")


def main():
    root = tk.Tk()
    app = GeneradorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
