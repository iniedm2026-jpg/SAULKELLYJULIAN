# -*- coding: utf-8 -*-
"""make_icon.py - genera app.ico (32x32 y 64x64, BGRA) sin dependencias: pasarela con barandal y brazos."""
import os
import struct

HERE = os.path.dirname(os.path.abspath(__file__))


def draw(n):
    px = [[(0, 0, 0, 0)] * n for _ in range(n)]
    s = n / 32.0

    def rect(x0, y0, x1, y1, c):
        for y in range(int(y0 * s), int(y1 * s)):
            for x in range(int(x0 * s), int(x1 * s)):
                if 0 <= x < n and 0 <= y < n:
                    px[y][x] = c

    def line(x0, y0, x1, y1, w, c):
        steps = int(max(abs(x1 - x0), abs(y1 - y0)) * s * 2) + 1
        for i in range(steps + 1):
            t = i / steps
            cx, cy = (x0 + (x1 - x0) * t) * s, (y0 + (y1 - y0) * t) * s
            for yy in range(int(cy - w * s / 2), int(cy + w * s / 2) + 1):
                for xx in range(int(cx - w * s / 2), int(cx + w * s / 2) + 1):
                    if 0 <= xx < n and 0 <= yy < n:
                        px[yy][xx] = c
    bg = (24, 38, 51, 255)
    rect(1, 1, 31, 31, bg)
    rect(3, 22, 29, 27, (130, 140, 150, 255))      # pasarela / compuerta
    orange = (0, 140, 255, 255)                     # BGRA -> naranja
    line(8, 22, 13, 9, 2.2, orange)                  # brazos
    line(24, 22, 19, 9, 2.2, orange)
    rect(4, 7, 28, 10, (60, 200, 255, 255))          # barandal (amarillo)
    rect(14, 23, 18, 26, (60, 60, 230, 255))         # cilindro (rojo)
    return px


def ico(sizes):
    imgs = []
    for n in sizes:
        px = draw(n)
        bmp_hdr = struct.pack('<IiiHHIIiiII', 40, n, n * 2, 1, 32, 0, n * n * 4, 0, 0, 0, 0)
        data = b''.join(bytes(px[y][x]) for y in range(n - 1, -1, -1) for x in range(n))
        mask = b'\x00' * (((n + 31) // 32) * 4 * n)
        imgs.append((n, bmp_hdr + data + mask))
    out = struct.pack('<HHH', 0, 1, len(imgs))
    off = 6 + 16 * len(imgs)
    for n, b in imgs:
        out += struct.pack('<BBBBHHII', n % 256, n % 256, 0, 0, 1, 32, len(b), off)
        off += len(b)
    for _, b in imgs:
        out += b
    return out


if __name__ == '__main__':
    p = os.path.join(HERE, 'app.ico')
    open(p, 'wb').write(ico([32, 64]))
    print('icono', p)
