# -*- coding: utf-8 -*-
"""CSV para crear la lista OPPSsimbolos (formato "ListSchema=" que el usuario importa en SharePoint) con los 8 símbolos
de siempre (mismos códigos que guarda el editor). Salida: pp11/borradores/OPPSsimbolos.csv"""
import json
import uuid

campos = [
    ('<Field ID="{fa564e0f-0c70-4ab9-b863-0177e6ddd247}" Type="Text" Name="Title" DisplayName="Title" Required="FALSE" '
     'SourceID="http://schemas.microsoft.com/sharepoint/v3" StaticName="Title" FromBaseType="TRUE" MaxLength="255" />'),
]


def texto(nombre, desc):
    return (f'<Field Description="{desc}" DisplayName="{nombre}" Format="Dropdown" IsModern="TRUE" MaxLength="255" '
            f'Name="{nombre}" Title="{nombre}" Type="Text" ID="{{{uuid.uuid4()}}}" StaticName="{nombre}" />')


campos += [
    texto("Codigo", "Tipo que guarda el editor. No cambiar: lo arma la pantalla Simbolos."),
    texto("Forma", "cuadrado, circulo, triangulo, rombo, pentagono, hexagono, estrella o anillo."),
    texto("Color", "Color de relleno #RRGGBB."),
    texto("Letra", "Letra opcional al centro (1 o 2 caracteres)."),
    texto("ColorLetra", "Color de la letra #RRGGBB."),
    (f'<Field Description="Orden en la lista del editor." DisplayName="Orden" Format="Dropdown" IsModern="TRUE" '
     f'Decimals="0" Name="Orden" Title="Orden" Type="Number" ID="{{{uuid.uuid4()}}}" StaticName="Orden" />'),
    texto("Estado", "Activo o Inactivo (inactivo: no aparece en el editor)."),
]

filas = [
    ("Lector de acceso (Prox.)", "lector", "cuadrado", "#FFD700", "", 1),
    ("Contacto magnético", "contacto", "cuadrado", "#22B14C", "", 2),
    ("Cámara fija", "camara", "triangulo", "#D13438", "", 3),
    ("Cámara PTZ", "camaraI", "circulo", "#D13438", "", 4),
    ("Teclado de alarma", "teclado", "circulo", "#0078D4", "", 5),
    ("Sirena de Puerta de Emergencia", "sirena", "estrella", "#8B2FC9", "", 6),
    ("Sensor de presencia", "presencia", "anillo", "#FFFFFF", "", 7),
    ("Lector biométrico", "biometrico", "cuadrado", "#FF69B4", "B", 8),
]
q = lambda v: '"' + str(v).replace('"', '""') + '"'  # noqa: E731
lineas = ["ListSchema=" + json.dumps({"schemaXmlList": campos}, ensure_ascii=False, separators=(",", ":")),
          ",".join(q(c) for c in ["Title", "Codigo", "Forma", "Color", "Letra", "ColorLetra", "Orden", "Estado"])]
lineas += [",".join(q(v) for v in (n, c, f, col, l, "#000000", o, "Activo")) for n, c, f, col, l, o in filas]
open("D:/ClaudeTemp/OPPS-final/pp11/borradores/OPPSsimbolos.csv", "w", encoding="utf-8-sig", newline="").write("\r\n".join(lineas) + "\r\n")
print("ok", len(filas), "filas")
