# Rendimiento medido · MIRAFLORES LOCKS V4 (MIRAFLORES_JUEGO_V4.3)

- Fecha: 2026-11-25 · Equipo: Intel(R) Core(TM) i7-9700 CPU @ 3.00GHz, 64 GB RAM · GPU (WebGL): ANGLE (NVIDIA, NVIDIA Quadro RTX 4000 (0x00001EB1) Direct3D11 vs_5_0 ps_5_0, D3D11)
- Navegador: Microsoft Edge sin ventana (CDP), 1600×900, `pruebas/rendimiento.mjs`. 300 cuadros por medición.
- Modo: **sin límite de cuadros** (sin sincronización vertical): los FPS reflejan el coste real.
- Carga del mundo: 10381 ms (desde el inicio del motor hasta "Listo"; el total con lectura de la página es mayor).
- El tiempo de cuadro p95 indica la estabilidad. Medido solo en este equipo; en GPU más modestas use Medio o Bajo.
- Llamadas de dibujo y triángulos incluyen sombras y posproceso de un cuadro completo.

| Calidad | Vista | FPS | Cuadro medio (ms) | Cuadro p95 (ms) | Llamadas de dibujo | Triángulos |
|---|---|---|---|---|---|---|
| bajo | general | 244.3 | 4.09 | 4.70 | 822 | 4.31 M |
| bajo | cvm_110435 | 288.6 | 3.46 | 4.00 | 482 | 4.37 M |
| bajo | aerea_2023 | 255.5 | 3.91 | 4.40 | 662 | 4.44 M |
| bajo | sur | 367.7 | 2.72 | 3.10 | 322 | 4.19 M |
| bajo | vertedero | 393.4 | 2.54 | 5.20 | 122 | 4.19 M |
| bajo | viaducto | 228.7 | 4.37 | 5.30 | 853 | 4.25 M |
| bajo | cocoli_aerea | 494.7 | 2.02 | 2.50 | 154 | 3.68 M |
| medio | general | 171.7 | 5.82 | 6.60 | 1467 | 5.67 M |
| medio | cvm_110435 | 223.0 | 4.48 | 5.50 | 749 | 5.79 M |
| medio | aerea_2023 | 189.7 | 5.27 | 6.50 | 970 | 5.87 M |
| medio | sur | 259.6 | 3.85 | 5.20 | 372 | 5.35 M |
| medio | vertedero | 235.5 | 4.25 | 7.70 | 175 | 5.45 M |
| medio | viaducto | 201.3 | 4.97 | 5.60 | 930 | 5.39 M |
| medio | cocoli_aerea | 290.3 | 3.45 | 4.50 | 264 | 4.41 M |
| alto | general | 164.2 | 6.09 | 7.80 | 1480 | 5.67 M |
| alto | cvm_110435 | 177.4 | 5.64 | 8.20 | 762 | 5.79 M |
| alto | aerea_2023 | 168.4 | 5.94 | 9.10 | 983 | 5.87 M |
| alto | sur | 231.2 | 4.32 | 7.20 | 385 | 5.35 M |
| alto | vertedero | 200.9 | 4.98 | 10.90 | 188 | 5.45 M |
| alto | viaducto | 192.0 | 5.21 | 6.10 | 942 | 5.39 M |
| alto | cocoli_aerea | 255.5 | 3.91 | 7.90 | 277 | 4.41 M |
| ultra | general | 142.8 | 7.00 | 10.80 | 1480 | 5.67 M |
| ultra | cvm_110435 | 148.6 | 6.73 | 11.20 | 762 | 5.79 M |
| ultra | aerea_2023 | 139.0 | 7.19 | 14.10 | 983 | 5.87 M |
| ultra | sur | 185.8 | 5.38 | 8.60 | 377 | 5.35 M |
| ultra | vertedero | 165.2 | 6.05 | 13.60 | 188 | 5.45 M |
| ultra | viaducto | 171.8 | 5.82 | 9.70 | 942 | 5.39 M |
| ultra | cocoli_aerea | 205.9 | 4.86 | 10.20 | 277 | 4.41 M |
