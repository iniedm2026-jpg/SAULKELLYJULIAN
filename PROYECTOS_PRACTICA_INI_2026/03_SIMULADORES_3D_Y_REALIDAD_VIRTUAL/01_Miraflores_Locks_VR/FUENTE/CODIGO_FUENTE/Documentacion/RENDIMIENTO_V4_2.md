# Rendimiento medido · MIRAFLORES LOCKS V4.2 (MIRAFLORES_JUEGO_V4.2)

- Fecha: 2026-11-23 · Equipo: Intel(R) Core(TM) i7-9700 CPU @ 3.00GHz, 64 GB RAM · GPU (WebGL): ANGLE (NVIDIA, NVIDIA Quadro RTX 4000 (0x00001EB1) Direct3D11 vs_5_0 ps_5_0, D3D11)
- Navegador: Microsoft Edge sin ventana (CDP), 1600×900, `pruebas/rendimiento.mjs`. 300 cuadros por medición.
- Modo: **sin límite de cuadros** (sin sincronización vertical): los FPS reflejan el coste real.
- Carga del mundo: 9465 ms (desde el inicio del motor hasta "Listo"; el total con lectura de la página es mayor).
- El tiempo de cuadro p95 indica la estabilidad. Medido solo en este equipo; en GPU más modestas use Medio o Bajo.
- Llamadas de dibujo y triángulos incluyen sombras y posproceso de un cuadro completo.

| Calidad | Vista | FPS | Cuadro medio (ms) | Cuadro p95 (ms) | Llamadas de dibujo | Triángulos |
|---|---|---|---|---|---|---|
| bajo | general | 260.3 | 3.84 | 4.70 | 779 | 3.87 M |
| bajo | cvm_110435 | 350.4 | 2.85 | 3.50 | 412 | 3.83 M |
| bajo | aerea_2023 | 329.0 | 3.04 | 3.40 | 552 | 3.85 M |
| bajo | sur | 485.5 | 2.06 | 2.50 | 232 | 3.80 M |
| bajo | vertedero | 439.5 | 2.28 | 1.60 | 61 | 3.77 M |
| bajo | viaducto | 250.5 | 3.99 | 4.50 | 806 | 3.88 M |
| bajo | cocoli_aerea | 589.3 | 1.70 | 1.50 | 60 | 3.74 M |
| medio | general | 183.2 | 5.46 | 6.10 | 1469 | 5.23 M |
| medio | cvm_110435 | 240.7 | 4.15 | 8.70 | 694 | 5.14 M |
| medio | aerea_2023 | 235.1 | 4.25 | 5.70 | 880 | 5.16 M |
| medio | sur | 285.8 | 3.50 | 5.80 | 264 | 5.06 M |
| medio | vertedero | 289.0 | 3.46 | 2.30 | 104 | 5.03 M |
| medio | viaducto | 222.3 | 4.50 | 5.00 | 874 | 5.15 M |
| medio | cocoli_aerea | 354.3 | 2.82 | 2.10 | 104 | 5.01 M |
| alto | general | 173.2 | 5.77 | 6.80 | 1482 | 5.23 M |
| alto | cvm_110435 | 197.6 | 5.06 | 12.90 | 707 | 5.14 M |
| alto | aerea_2023 | 193.2 | 5.18 | 11.40 | 893 | 5.16 M |
| alto | sur | 253.1 | 3.95 | 24.60 | 277 | 5.06 M |
| alto | vertedero | 228.1 | 4.38 | 2.60 | 117 | 5.03 M |
| alto | viaducto | 211.0 | 4.74 | 5.90 | 887 | 5.15 M |
| alto | cocoli_aerea | 235.7 | 4.24 | 2.50 | 117 | 5.01 M |
| ultra | general | 144.5 | 6.92 | 10.70 | 1482 | 5.23 M |
| ultra | cvm_110435 | 163.1 | 6.13 | 23.70 | 707 | 5.14 M |
| ultra | aerea_2023 | 157.7 | 6.34 | 19.00 | 893 | 5.16 M |
| ultra | sur | 203.2 | 4.92 | 33.50 | 277 | 5.06 M |
| ultra | vertedero | 156.1 | 6.41 | 4.20 | 123 | 5.05 M |
| ultra | viaducto | 174.6 | 5.73 | 10.40 | 887 | 5.15 M |
| ultra | cocoli_aerea | 188.7 | 5.30 | 7.30 | 117 | 5.01 M |
