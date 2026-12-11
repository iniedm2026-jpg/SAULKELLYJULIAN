# Rendimiento medido · MIRAFLORES LOCKS V4.1 (MIRAFLORES_JUEGO_V4)

- Fecha: 2026-11-23 · Equipo: Intel(R) Core(TM) i7-9700 CPU @ 3.00GHz, 64 GB RAM · GPU (WebGL): ANGLE (NVIDIA, NVIDIA Quadro RTX 4000 (0x00001EB1) Direct3D11 vs_5_0 ps_5_0, D3D11)
- Navegador: Microsoft Edge sin ventana (CDP), 1600×900, `pruebas/rendimiento.mjs`. 300 cuadros por medición.
- Modo: **sin límite de cuadros** (sin sincronización vertical): los FPS reflejan el coste real.
- Carga del mundo: 8918 ms (desde el inicio del motor hasta "Listo"; el total con lectura de la página es mayor).
- El tiempo de cuadro p95 indica la estabilidad. Medido solo en este equipo; en GPU más modestas use Medio o Bajo.
- Llamadas de dibujo y triángulos incluyen sombras y posproceso de un cuadro completo.

| Calidad | Vista | FPS | Cuadro medio (ms) | Cuadro p95 (ms) | Llamadas de dibujo | Triángulos |
|---|---|---|---|---|---|---|
| bajo | general | 291.6 | 3.43 | 4.00 | 757 | 3.83 M |
| bajo | cvm_110435 | 378.9 | 2.64 | 3.10 | 377 | 3.79 M |
| bajo | aerea_2023 | 326.8 | 3.06 | 3.80 | 512 | 3.81 M |
| bajo | sur | 451.8 | 2.21 | 2.20 | 204 | 3.76 M |
| bajo | vertedero | 440.5 | 2.27 | 1.70 | 62 | 3.74 M |
| bajo | viaducto | 274.6 | 3.64 | 4.00 | 770 | 3.84 M |
| bajo | cocoli_aerea | 944.1 | 1.06 | 1.30 | 37 | 3.69 M |
| medio | general | 175.8 | 5.69 | 6.60 | 1439 | 5.18 M |
| medio | cvm_110435 | 237.2 | 4.22 | 11.30 | 657 | 5.09 M |
| medio | aerea_2023 | 233.5 | 4.28 | 6.70 | 836 | 5.11 M |
| medio | sur | 273.1 | 3.66 | 3.50 | 236 | 5.01 M |
| medio | vertedero | 284.8 | 3.51 | 2.40 | 105 | 4.99 M |
| medio | viaducto | 238.7 | 4.19 | 6.80 | 837 | 5.10 M |
| medio | cocoli_aerea | 386.4 | 2.59 | 3.10 | 67 | 4.94 M |
| alto | general | 175.6 | 5.69 | 6.60 | 1452 | 5.18 M |
| alto | cvm_110435 | 199.4 | 5.01 | 18.00 | 670 | 5.09 M |
| alto | aerea_2023 | 192.1 | 5.21 | 12.70 | 849 | 5.11 M |
| alto | sur | 255.3 | 3.92 | 3.10 | 249 | 5.01 M |
| alto | vertedero | 220.4 | 4.54 | 2.30 | 118 | 4.99 M |
| alto | viaducto | 210.3 | 4.75 | 7.20 | 850 | 5.10 M |
| alto | cocoli_aerea | 300.0 | 3.33 | 5.70 | 80 | 4.94 M |
| ultra | general | 143.6 | 6.96 | 12.10 | 1452 | 5.18 M |
| ultra | cvm_110435 | 162.2 | 6.17 | 32.10 | 670 | 5.09 M |
| ultra | aerea_2023 | 155.8 | 6.42 | 21.00 | 855 | 5.14 M |
| ultra | sur | 207.8 | 4.81 | 3.40 | 249 | 5.01 M |
| ultra | vertedero | 178.9 | 5.59 | 5.80 | 118 | 4.99 M |
| ultra | viaducto | 173.3 | 5.77 | 13.40 | 850 | 5.10 M |
| ultra | cocoli_aerea | 248.1 | 4.03 | 7.80 | 80 | 4.94 M |
