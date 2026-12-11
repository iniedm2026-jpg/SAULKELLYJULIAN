# MIRAFLORES LOCKS V4 · Verificación final (2026-11-23)

**Equipo y navegador**
- Windows 10 Pro, NVIDIA Quadro RTX 4000 (ANGLE D3D11), Core i7-9700, 64 GB.
- Microsoft Edge sin ventana, controlado por CDP, a 1600×900.

**Leyenda:** ✅ ejecutado y superado · 👁 inspeccionado en capturas · ⚠ pendiente de verificación manual.

| Criterio | Estado | Resultado / evidencia |
|---|---|---|
| Prueba funcional completa (`npm test`) | ✅ | **45 de 45** comprobaciones superadas. Incluye compuertas, enclavamientos, dos tránsitos de 13 de 13 etapas, locomotoras sin superposición (mínimo 19,2 m entre centros), recorrido guiado ×3, presets y consola sin errores. Salida en `RESULTADOS_PRUEBAS.txt`. |
| Pruebas nuevas de la V4 | ✅ | Vertedero sobre el eje OSM con la dirección correcta (0,93; −0,36). Lago a 16,5 m aguas arriba y poza a 0 m aguas abajo, con el lago recortado en las compuertas. Se camina sobre el viaducto (y = 18,00 m, etiqueta "viaducto"). Puentes de calle y viaducto construidos. |
| Comparación en planta con el satélite | 👁 | `Capturas_V4/comparacion/CMP_*.jpg` en 17 sectores. Cada lámina muestra satélite, juego, mezcla al 50 % y bordes, con las correcciones marcadas. `AD_*.jpg` compara V3, V4 y satélite. |
| Validación oblicua | 👁 | `Capturas_V4/antes_despues/LAMINA_*.jpg`: 9 vistas con la misma cámara en la V3 y la V4. |
| Sin geometría flotante ni enterrada en lo nuevo | 👁 ✅ | El terreno bajo la represa se rebaja (antes asomaba entre las pilas). Las pilas llegan al terreno o al lecho. Los estribos llegan al suelo. La vegetación se excluye a menos de 3 m de los puentes. |
| Calles conectadas | 👁 | Las vías largas ya no se descartan: aparece la calle del dique de Cocolí. Los puentes comparten la rasante de su calzada. |
| Rendimiento | ✅ | V4 frente a V3 en la misma sesión, sin límite de cuadros, en 6 vistas: Bajo 258–457 / 246–516 FPS; Medio 186–281 / 180–278; Alto 172–255 / 172–239; Ultra 144–207 / 144–207. Con sincronización vertical, 60 FPS. Carga del mundo: 6,0 s frente a 5,8 s. |
| Recorrido grabado | ✅ | `Capturas_V4/recorrido_V4.webm`: 67,4 s, 1600×900, VP9. Se comprobó reproduciéndolo y extrayendo cuadros. |
| Doble clic en el `.bat`, ratón, Esc, audio y otras GPU | ⚠ | Sin cambios funcionales respecto a la V3. No se pueden probar en el navegador sin ventana. |
