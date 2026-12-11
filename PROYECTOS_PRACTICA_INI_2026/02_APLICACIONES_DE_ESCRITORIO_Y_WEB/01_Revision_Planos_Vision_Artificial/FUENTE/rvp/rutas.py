"""Rutas de la aplicación y configuración persistente del usuario."""
import json
import os
import sys
from pathlib import Path

CARPETA_BASE = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "RevisionPlanos"
ARCHIVO_CONFIG = CARPETA_BASE / "configuracion.json"

CONFIG_PREDETERMINADA = {
    "carpeta_datos": str(CARPETA_BASE / "datos"),
    "dpi_render": 150,
    "dpi_rotulo": 300,
    "max_hojas": 60,
    "ocr_activo": True,
    "ocr_contraste": True,  # lectura OCR de contraste de los PDF con texto vectorial (contraste.py)
    "ocr_idioma": "es-MX",
    "detector_simbolos": True,  # detector entrenado de símbolos en hojas sin objetos de Inventor
    "usuario": "",
    "carpeta_resultados": "",  # destino sugerido de los reportes (p. ej. «Nuevo visor artificial/06_resultados»)
    "carpeta_conocimiento": "",  # «Nuevo visor artificial/05_conocimiento» para exportar decisiones
    "patron_numero": "",  # expresión regular del número de plano cuando el cajetín no lo rotula
    "ia": {
        "activa": False,
        "proveedor": "Azure OpenAI",
        "endpoint": "",
        "modelo": "",
        "version_api": "2024-10-21",
        "clave_cifrada": "",
        "max_hojas": 10,
        "tiempo_espera": 120,
    },
}


def recurso(nombre: str) -> Path:
    """Ruta de un archivo incluido en rvp/recursos (también dentro del ejecutable)."""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    return base / "rvp" / "recursos" / nombre


def _mezclar(base: dict, extra: dict) -> dict:
    salida = dict(base)
    for clave, valor in extra.items():
        if isinstance(valor, dict) and isinstance(base.get(clave), dict):
            salida[clave] = _mezclar(base[clave], valor)
        else:
            salida[clave] = valor
    return salida


def cargar_config() -> dict:
    CARPETA_BASE.mkdir(parents=True, exist_ok=True)
    if ARCHIVO_CONFIG.exists():
        try:
            return _mezclar(CONFIG_PREDETERMINADA, json.loads(ARCHIVO_CONFIG.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            pass
    return json.loads(json.dumps(CONFIG_PREDETERMINADA))


def guardar_config(config: dict) -> None:
    CARPETA_BASE.mkdir(parents=True, exist_ok=True)
    ARCHIVO_CONFIG.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")


def carpeta_datos(config: dict) -> Path:
    ruta = Path(config.get("carpeta_datos") or CONFIG_PREDETERMINADA["carpeta_datos"])
    ruta.mkdir(parents=True, exist_ok=True)
    return ruta


def usuario_actual(config: dict) -> str:
    return (config.get("usuario") or os.environ.get("USERNAME") or "usuario").strip()
