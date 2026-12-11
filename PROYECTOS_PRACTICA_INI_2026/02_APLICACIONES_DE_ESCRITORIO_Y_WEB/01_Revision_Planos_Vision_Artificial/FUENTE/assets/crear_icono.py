"""Genera el ícono de la aplicación (rvp/recursos/rvp.ico y rvp.png)."""
from pathlib import Path

from PIL import Image, ImageDraw

DESTINO = Path(__file__).resolve().parent.parent / "rvp" / "recursos"


def dibujar(lado=256):
    img = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = lado / 256
    d.rounded_rectangle([8 * s, 8 * s, 248 * s, 248 * s], radius=44 * s, fill=(0, 62, 108, 255))
    # hoja de plano
    d.rectangle([44 * s, 50 * s, 176 * s, 206 * s], fill=(255, 255, 255, 255))
    d.rectangle([52 * s, 58 * s, 168 * s, 198 * s], outline=(0, 62, 108, 255), width=max(1, int(3 * s)))
    d.rectangle([112 * s, 164 * s, 168 * s, 198 * s], outline=(0, 62, 108, 255), width=max(1, int(3 * s)))
    for y in (176, 187):
        d.line([118 * s, y * s, 162 * s, y * s], fill=(0, 62, 108, 255), width=max(1, int(2 * s)))
    for x0, y0, x1, y1 in ((66, 78, 140, 78), (66, 78, 66, 140), (66, 110, 120, 110), (100, 78, 100, 150)):
        d.line([x0 * s, y0 * s, x1 * s, y1 * s], fill=(15, 92, 153, 255), width=max(1, int(4 * s)))
    # lupa
    d.ellipse([132 * s, 112 * s, 212 * s, 192 * s], outline=(108, 180, 240, 255), width=max(2, int(12 * s)))
    d.line([200 * s, 182 * s, 232 * s, 216 * s], fill=(108, 180, 240, 255), width=max(2, int(16 * s)))
    # verificación
    d.line([152 * s, 152 * s, 166 * s, 166 * s], fill=(56, 160, 60, 255), width=max(2, int(8 * s)))
    d.line([166 * s, 166 * s, 192 * s, 136 * s], fill=(56, 160, 60, 255), width=max(2, int(8 * s)))
    return img


if __name__ == "__main__":
    DESTINO.mkdir(parents=True, exist_ok=True)
    img = dibujar(256)
    img.save(DESTINO / "rvp.png")
    img.save(DESTINO / "rvp.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    print("Ícono generado en", DESTINO)
