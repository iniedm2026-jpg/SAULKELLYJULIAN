// panel.js - paneles de interfaz dentro de la realidad virtual (lienzo 2D -> textura en un plano 3D).
// El HUD HTML no se ve dentro del visor; estos paneles se dibujan con canvas (sin fuentes externas,
// funciona sin Internet) y se accionan con el rayo de los mandos (coordenadas UV -> boton).
import * as THREE from 'three'

export class CanvasPanel {
  constructor(wPx, hPx, wM) {
    this.w = wPx
    this.h = hPx
    this.canvas = document.createElement('canvas')
    this.canvas.width = wPx
    this.canvas.height = hPx
    this.ctx = this.canvas.getContext('2d')
    this.tex = new THREE.CanvasTexture(this.canvas)
    this.tex.colorSpace = THREE.SRGBColorSpace
    this.tex.anisotropy = 4
    const hM = (wM * hPx) / wPx
    // siempre por delante de la escena (incluida la silueta de la pieza seleccionada)
    this.mat = new THREE.MeshBasicMaterial({ map: this.tex, transparent: true, toneMapped: false, depthTest: false, depthWrite: false, side: THREE.DoubleSide })
    this.mesh = new THREE.Mesh(new THREE.PlaneGeometry(wM, hM), this.mat)
    this.mesh.renderOrder = 1000
    this.mesh.userData.xrPanel = this
    this.buttons = []
    this.hover = null
  }

  // dibuja con fn(ui); ui.button(...) registra zonas pulsables
  draw(fn) {
    const g = this.ctx
    this.buttons = []
    g.clearRect(0, 0, this.w, this.h)
    const ui = {
      g,
      w: this.w,
      h: this.h,
      panel: (x, y, w, h, fill = 'rgba(10,20,30,0.92)', r = 22) => {
        g.fillStyle = fill
        roundRect(g, x, y, w, h, r)
        g.fill()
      },
      text: (s, x, y, size = 30, color = '#e9f1f7', weight = '', align = 'left') => {
        g.font = `${weight} ${size}px system-ui, Segoe UI, Roboto, Arial, sans-serif`
        g.fillStyle = color
        g.textAlign = align
        g.textBaseline = 'alphabetic'
        g.fillText(s, x, y)
        g.textAlign = 'left'
      },
      // texto con ajuste de linea; devuelve la y final
      para: (s, x, y, maxW, size = 26, color = '#cfdbe6', lh = 1.3, maxLines = 99) => {
        g.font = `${size}px system-ui, Segoe UI, Roboto, Arial, sans-serif`
        g.fillStyle = color
        const words = String(s || '').split(/\s+/)
        let line = ''
        let n = 0
        for (const wd of words) {
          const t = line ? line + ' ' + wd : wd
          if (g.measureText(t).width > maxW && line) {
            if (++n > maxLines) return y
            g.fillText(n === maxLines && words.length ? line + ' …' : line, x, y)
            y += size * lh
            line = wd
            if (n === maxLines) return y
          } else line = t
        }
        if (line) {
          g.fillText(line, x, y)
          y += size * lh
        }
        return y
      },
      button: (id, x, y, w, h, label, opt = {}) => {
        const hov = this.hover === id
        const base = opt.active ? opt.activeColor || '#ff8a00' : opt.color || '#22364a'
        g.fillStyle = hov ? lighten(base) : base
        roundRect(g, x, y, w, h, 16)
        g.fill()
        g.lineWidth = hov ? 5 : 2
        g.strokeStyle = hov ? '#ffffff' : 'rgba(255,255,255,0.25)'
        g.stroke()
        g.font = `bold ${opt.size || 30}px system-ui, Segoe UI, Roboto, Arial, sans-serif`
        g.fillStyle = opt.textColor || '#ffffff'
        g.textAlign = 'center'
        g.textBaseline = 'middle'
        g.fillText(label, x + w / 2, y + h / 2 + 1)
        g.textAlign = 'left'
        g.textBaseline = 'alphabetic'
        this.buttons.push({ id, x, y, w, h, act: opt.act })
      },
    }
    fn(ui)
    this.tex.needsUpdate = true
  }

  // uv de la interseccion -> boton
  hit(uv) {
    if (!uv) return null
    const px = uv.x * this.w
    const py = (1 - uv.y) * this.h
    return this.buttons.find((b) => px >= b.x && px <= b.x + b.w && py >= b.y && py <= b.y + b.h) || null
  }
}

function roundRect(g, x, y, w, h, r) {
  g.beginPath()
  g.moveTo(x + r, y)
  g.arcTo(x + w, y, x + w, y + h, r)
  g.arcTo(x + w, y + h, x, y + h, r)
  g.arcTo(x, y + h, x, y, r)
  g.arcTo(x, y, x + w, y, r)
  g.closePath()
}

function lighten(hex) {
  const c = new THREE.Color(hex)
  c.lerp(new THREE.Color('#ffffff'), 0.25)
  return '#' + c.getHexString()
}
