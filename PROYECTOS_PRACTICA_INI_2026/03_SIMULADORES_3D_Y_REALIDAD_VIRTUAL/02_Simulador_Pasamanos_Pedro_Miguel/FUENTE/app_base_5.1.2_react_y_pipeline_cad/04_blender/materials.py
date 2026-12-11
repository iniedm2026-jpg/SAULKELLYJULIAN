# -*- coding: utf-8 -*-
"""materials.py - Materiales PBR sencillos a partir de los colores de la cache OGS de Inventor."""
import bpy


def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def make_material(name, diffuse, metal=False, glossiness=None):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    r, g, b = [srgb_to_linear(max(0.0, min(1.0, x))) for x in (diffuse or (0.6, 0.6, 0.6))[:3]]
    bsdf.inputs['Base Color'].default_value = (r, g, b, 1.0)
    # metales: acero/inoxidable/aluminio; pinturas: dielectrico satinado
    bsdf.inputs['Metallic'].default_value = 0.85 if metal else 0.0
    rough = 0.45
    if glossiness is not None:
        try:
            rough = max(0.15, min(0.9, 1.0 - float(glossiness)))
        except (TypeError, ValueError):
            pass
    bsdf.inputs['Roughness'].default_value = rough
    mat.diffuse_color = (r, g, b, 1.0)
    return mat


def env_materials():
    """Materiales del escenario (suelo, marcas de seguridad)."""
    out = {}
    out['floor'] = make_material('ENV_Suelo_Concreto', (0.42, 0.43, 0.44), False, 0.2)
    out['safety'] = make_material('ENV_Marca_Seguridad', (0.95, 0.75, 0.05), False, 0.4)
    return out
