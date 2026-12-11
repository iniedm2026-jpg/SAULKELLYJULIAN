# -*- coding: utf-8 -*-
"""
Paquete de análisis geométrico de recámaras a partir de nubes de puntos .PTS.

Módulos:
    io_pts        Lectura/validación del .PTS y caché binaria columnar (memmap).
    validation    Validación de la nube completa (rangos, cuantización, densidad, duplicados, outliers).
    frame         Orientación de la recámara y sistema de coordenadas local.
    walls         Caras de pared: seguimiento, extracción a resolución completa, planos robustos, ruido.
    registration  Diagnóstico y corrección del registro relativo entre márgenes.
    grid          Rejillas (Y,Z), superficie base, tolerancia local y clases de desviación.
    protrusions   Detección, segmentación e inventario de protuberancias.
    fenders       Identificación del sistema de defensas (líneas, cobertura, faltantes).
    clearance     Luz libre W(Y,Z) operable (incluye defensas) y entre paramentos de concreto.
    sections      Secciones transversales cada N m y secciones críticas.
    maps          Mapas, planos de protuberancias, vista superior y validación visual.
    meshes        Reconstrucción de mallas y escritura STL/PLY/OBJ/GLB.
    viewer        Visor 3D HTML interactivo (autocontenido, sin conexión).
    report        CSV/XLSX, textos de validación, control de calidad.
    report_html   Reporte técnico HTML/PDF y resumen global.
    verify        Verificación de que cada archivo de salida se puede abrir.
    pipeline      Orquestación de etapas de cálculo.
    outputs       Generación de todos los productos.

Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
Uso interno ACP. Las salidas son apoyo técnico y requieren validación por el rol competente.
"""

__version__ = "1.3.0"
