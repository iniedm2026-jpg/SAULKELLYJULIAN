# Rendimiento medido · MIRAFLORES LOCKS V4.2 (MIRAFLORES_JUEGO_V4.2)

- Fecha: 2026-11-24 · Equipo: Intel(R) Core(TM) i7-9700 CPU @ 3.00GHz, 64 GB RAM · GPU (WebGL): ANGLE (NVIDIA, NVIDIA Quadro RTX 4000 (0x00001EB1) Direct3D11 vs_5_0 ps_5_0, D3D11)
- Navegador: Microsoft Edge sin ventana (CDP), 1600×900, `pruebas/rendimiento.mjs`. 300 cuadros por medición.
- Modo: **sin límite de cuadros** (sin sincronización vertical): los FPS reflejan el coste real.
- Carga del mundo: 8992 ms (desde el inicio del motor hasta "Listo"; el total con lectura de la página es mayor).
- El tiempo de cuadro p95 indica la estabilidad. Medido solo en este equipo; en GPU más modestas use Medio o Bajo.
- Llamadas de dibujo y triángulos incluyen sombras y posproceso de un cuadro completo.

| Calidad | Vista | FPS | Cuadro medio (ms) | Cuadro p95 (ms) | Llamadas de dibujo | Triángulos |
|---|---|---|---|---|---|---|
| bajo | general | 259.2 | 3.86 | 4.60 | 779 | 3.87 M |
| bajo | cvm_110435 | 392.0 | 2.55 | 2.90 | 412 | 3.83 M |
| bajo | aerea_2023 | 343.4 | 2.91 | 3.40 | 552 | 3.85 M |
| bajo | sur | 461.6 | 2.17 | 2.40 | 232 | 3.80 M |
| bajo | vertedero | 428.6 | 2.33 | 1.60 | 61 | 3.77 M |
| bajo | viaducto | 252.9 | 3.95 | 4.80 | 806 | 3.88 M |
| bajo | cocoli_aerea | 591.1 | 1.69 | 1.80 | 60 | 3.74 M |
| medio | general | 181.5 | 5.51 | 6.80 | 1469 | 5.23 M |
| medio | cvm_110435 | 238.1 | 4.20 | 9.30 | 694 | 5.14 M |
| medio | aerea_2023 | 224.7 | 4.45 | 7.40 | 880 | 5.16 M |
| medio | sur | 266.8 | 3.75 | 5.80 | 264 | 5.06 M |
| medio | vertedero | 270.0 | 3.70 | 2.70 | 104 | 5.03 M |
| medio | viaducto | 180.7 | 5.53 | 7.20 | 874 | 5.15 M |
| medio | cocoli_aerea | 268.4 | 3.73 | 2.90 | 104 | 5.01 M |
| alto | general | 172.8 | 5.79 | 7.10 | 1482 | 5.23 M |
| alto | cvm_110435 | 195.2 | 5.12 | 15.20 | 707 | 5.14 M |
| alto | aerea_2023 | 188.4 | 5.31 | 12.20 | 893 | 5.16 M |
| alto | sur | 255.3 | 3.92 | 24.10 | 277 | 5.06 M |
| alto | vertedero | 223.0 | 4.48 | 2.70 | 117 | 5.03 M |
| alto | viaducto | 206.7 | 4.84 | 7.30 | 887 | 5.15 M |
| alto | cocoli_aerea | 273.0 | 3.66 | 2.80 | 117 | 5.01 M |
| ultra | general | 135.8 | 7.36 | 13.30 | 1482 | 5.23 M |
| ultra | cvm_110435 | 161.3 | 6.20 | 25.90 | 707 | 5.14 M |
| ultra | aerea_2023 | 154.6 | 6.47 | 21.80 | 893 | 5.16 M |
| ultra | sur | 203.5 | 4.91 | 41.00 | 277 | 5.06 M |
| ultra | vertedero | 182.0 | 5.49 | 5.50 | 117 | 5.03 M |
| ultra | viaducto | 175.4 | 5.70 | 12.40 | 887 | 5.15 M |
| ultra | cocoli_aerea | 228.2 | 4.38 | 5.90 | 117 | 5.01 M |
