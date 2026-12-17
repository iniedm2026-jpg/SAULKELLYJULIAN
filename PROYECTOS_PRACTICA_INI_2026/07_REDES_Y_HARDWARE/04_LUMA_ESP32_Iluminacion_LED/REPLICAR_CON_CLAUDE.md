# Replicar o continuar con Claude: LUMA 2.0 con ESP32

El proyecto completo y su guía de continuación están en el repositorio **https://github.com/kellyreyespro/ESP32**:

- [REPLICAR_CON_CLAUDE.md](https://github.com/kellyreyespro/ESP32/blob/main/REPLICAR_CON_CLAUDE.md): requisitos (Python, esptool, PlatformIO), dónde está cada parte, el prompt para Claude Code y el flujo para compilar e instalar.
- [GUIA_DE_USO.md](https://github.com/kellyreyespro/ESP32/blob/main/GUIA_DE_USO.md): cómo se usa.
- [LUMA_2.0/VERSION_PUBLICA.md](https://github.com/kellyreyespro/ESP32/blob/main/LUMA_2.0/VERSION_PUBLICA.md): cómo generar un PIN nuevo y la imagen `littlefs.bin`, que no se publican.

## Reglas para quien continúe
- Antes de escribir en la placa, exporte la configuración desde **Diagnóstico** en Studio.
- No suba el PIN, `admin.json`, `wsec.json`, `littlefs.bin` ni volcados de flash.
- Mantenga el brillo máximo del 5 % y el límite de corriente, salvo que se decida otra cosa.
- Pruebe en la ESP32 y deje el registro en `LUMA_2.0/pruebas/`.
