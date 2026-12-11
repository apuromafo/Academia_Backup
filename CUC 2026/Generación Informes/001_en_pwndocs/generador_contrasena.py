#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generador de contraseñas seguras.

Requisitos:
  - 8 caracteres totales
  - Al menos 1 mayúscula (A-Z)
  - Al menos 1 minúscula (a-z)
  - Al menos 1 número (0-9)
"""

import argparse
import random
import string


def generar_contrasena(longitud: int = 8, incluir_simbolos: bool = False) -> str:
    """
    Genera una contraseña que cumple los requisitos mínimos:
      * al menos 1 mayúscula
      * al menos 1 minúscula
      * al menos 1 dígito
    """
    if longitud < 3:
        raise ValueError("La longitud mínima debe ser 3 (mayúscula, minúscula, número).")

    mayusculas = string.ascii_uppercase
    minusculas = string.ascii_lowercase
    digitos = string.digits
    simbolos = string.punctuation if incluir_simbolos else ""

    # Caracteres obligatorios (uno de cada categoría requerida)
    obligatorios = [
        random.choice(mayusculas),
        random.choice(minusculas),
        random.choice(digitos),
    ]

    # Pool para el resto de caracteres
    pool = mayusculas + minusculas + digitos + simbolos

    # Rellenar hasta alcanzar la longitud solicitada
    restantes = [random.choice(pool) for _ in range(longitud - len(obligatorios))]

    # Combinar y mezclar para que los obligatorios no estén siempre al principio
    contrasena_lista = obligatorios + restantes
    random.shuffle(contrasena_lista)

    return "".join(contrasena_lista)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generador de contraseñas seguras (8 caracteres, mayúscula, minúscula y número)."
    )
    parser.add_argument(
        "-l",
        "--longitud",
        type=int,
        default=8,
        help="Longitud de la contraseña (mínimo 3, por defecto 8).",
    )
    parser.add_argument(
        "-s",
        "--simbolos",
        action="store_true",
        help="Incluye simbolos adicionales ademas de los requisitos minimos.",
    )
    parser.add_argument(
        "-n",
        "--cantidad",
        type=int,
        default=1,
        help="Número de contraseñas a generar (por defecto 1).",
    )

    args = parser.parse_args()

    if args.longitud < 3:
        print("❌ Error: La longitud mínima es 3 caracteres.")
        return

    for i in range(args.cantidad):
        pwd = generar_contrasena(args.longitud, args.simbolos)
        etiqueta = f"[{i + 1}] " if args.cantidad > 1 else ""
        print(f"{etiqueta}{pwd}")


if __name__ == "__main__":
    main()
