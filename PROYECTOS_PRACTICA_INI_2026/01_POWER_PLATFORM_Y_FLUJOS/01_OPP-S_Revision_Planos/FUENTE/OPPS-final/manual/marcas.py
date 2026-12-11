"""Reemplaza las listas de marcadores de manual.py (coordenadas: inicio del elemento, centro vertical)."""
p = "D:/ClaudeTemp/OPPS-final/manual/manual.py"
s = open(p, encoding="utf-8").read()
nuevas = {
    "ini_11_inicio_nuevo_proyecto": "[(23, 131), (988, 131), (1283, 131), (1452, 131), (1660, 131), (1840, 131), (46, 329), (228, 211), (226, 338), (692, 206), (1096, 206), (1420, 240), (1420, 279)]",
    "ini_08_crear_formulario_lleno": "[(26, 134), (1468, 134), (1596, 134), (1834, 134), (26, 253), (26, 346), (26, 485), (26, 578), (26, 671), (26, 764), (484, 764), (966, 206), (966, 726)]",
    "opps_08_editor_anotado": "[(27, 123), (27, 335), (27, 646), (355, 125), (358, 731), (355, 779), (1420, 123), (1418, 370), (1420, 448), (1420, 699)]",
    "opps_09_editor_simbolos_leyenda": "[(1420, 180), (1420, 609), (1418, 643), (1418, 680), (1418, 760), (1418, 802)]",
    "opps_14_editor_pdf": "[(24, 129), (278, 129), (760, 129), (1405, 129), (1606, 129), (346, 180), (24, 779), (150, 779)]",
    "ini_25_trazabilidad_rechazo": "[(24, 131), (172, 131), (1335, 131), (1583, 131), (1760, 131), (28, 196), (424, 199), (424, 715), (424, 812)]",
    "ini_15_aprobar_rechazar_elegido": "[(546, 305), (446, 500), (446, 650), (446, 711), (690, 708), (1110, 203), (1430, 203)]",
    "ini_17_motivo_escrito": "[(465, 449), (550, 570), (768, 600), (455, 719), (1208, 719)]",
    "opps_11_confirmar_envio_lleno": "[(588, 180), (583, 253), (588, 293), (588, 330), (588, 628), (583, 682)]",
    "opps_17_confirmar_envio_pdf": "[(984, 682)]",
    "opps_02_inicio_asignar": "[(1306, 276)]",
    "opps_05_inicio_en_revision": "[(1306, 276), (1306, 316)]",
    "opps_18_inicio_listo_finalizar": "[(1306, 276)]",
    "opps_21_inicio_rechazados": "[(1306, 276), (1514, 276)]",
}
for nombre, lista in nuevas.items():
    i = s.index(f'figura("{nombre}"')
    a = s.index("[", i)
    b = s.index("]", a)
    s = s[:a] + lista + s[b + 1:]
    print("ok", nombre)
open(p, "w", encoding="utf-8").write(s)
