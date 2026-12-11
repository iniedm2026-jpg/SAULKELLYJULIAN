# Rendimiento medido · MIRAFLORES LOCKS V3 (MIRAFLORES_JUEGO_V3)

- Fecha: 2026-11-23 · Equipo: Intel(R) Core(TM) i7-9700 CPU @ 3.00GHz, 64 GB RAM · GPU (WebGL): ANGLE (NVIDIA, NVIDIA Quadro RTX 4000 (0x00001EB1) Direct3D11 vs_5_0 ps_5_0, D3D11)
- Navegador: Microsoft Edge sin ventana (CDP), 1600×900, `pruebas/rendimiento.mjs`. 300 cuadros por medición.
- Modo: **sin límite de cuadros** (sin sincronización vertical): los FPS reflejan el coste real.
- Carga del mundo: 5755 ms (desde el inicio del motor hasta "Listo"; el total con lectura de la página es mayor).
- El tiempo de cuadro p95 indica la estabilidad. Medido solo en este equipo; en GPU más modestas use Medio o Bajo.
- Llamadas de dibujo y triángulos incluyen sombras y posproceso de un cuadro completo.

| Calidad | Vista | FPS | Cuadro medio (ms) | Cuadro p95 (ms) | Llamadas de dibujo | Triángulos |
|---|---|---|---|---|---|---|
| bajo | general | 264.4 | 3.78 | 4.60 | 751 | 3.88 M |
| bajo | cvm_110435 | 381.9 | 2.62 | 3.10 | 374 | 3.84 M |
| bajo | aerea_2023 | 328.3 | 3.05 | 3.60 | 507 | 3.85 M |
| bajo | sur | 431.3 | 2.32 | 3.00 | 201 | 3.81 M |
| bajo | vertedero | 515.9 | 1.94 | 1.90 | 58 | 3.79 M |
| bajo | viaducto | 246.3 | 4.06 | 4.90 | 764 | 3.88 M |
| medio | general | 180.4 | 5.54 | 6.50 | 1430 | 5.27 M |
| medio | cvm_110435 | 242.0 | 4.13 | 9.80 | 652 | 5.19 M |
| medio | aerea_2023 | 229.4 | 4.36 | 7.20 | 829 | 5.21 M |
| medio | sur | 278.3 | 3.59 | 3.20 | 231 | 5.12 M |
| medio | vertedero | 248.8 | 4.02 | 2.40 | 98 | 5.11 M |
| medio | viaducto | 225.6 | 4.43 | 5.10 | 829 | 5.19 M |
| alto | general | 171.9 | 5.82 | 7.00 | 1443 | 5.27 M |
| alto | cvm_110435 | 197.9 | 5.05 | 18.40 | 665 | 5.19 M |
| alto | aerea_2023 | 190.1 | 5.26 | 12.80 | 842 | 5.21 M |
| alto | sur | 238.7 | 4.19 | 10.10 | 244 | 5.12 M |
| alto | vertedero | 220.7 | 4.53 | 3.30 | 111 | 5.11 M |
| alto | viaducto | 208.4 | 4.80 | 6.30 | 842 | 5.19 M |
| ultra | general | 143.7 | 6.96 | 11.70 | 1443 | 5.27 M |
| ultra | cvm_110435 | 162.2 | 6.16 | 32.20 | 665 | 5.19 M |
| ultra | aerea_2023 | 154.9 | 6.46 | 22.80 | 842 | 5.21 M |
| ultra | sur | 206.7 | 4.84 | 3.50 | 244 | 5.12 M |
| ultra | vertedero | 180.9 | 5.53 | 9.80 | 111 | 5.11 M |
| ultra | viaducto | 170.6 | 5.86 | 12.50 | 842 | 5.19 M |
