// useKeys.js - estado del teclado para el controlador del jugador (WASD, Shift, Space).
export const keys = { w: false, a: false, s: false, d: false, shift: false, space: false, crouch: false }

const MAP = { KeyW: 'w', ArrowUp: 'w', KeyA: 'a', ArrowLeft: 'a', KeyS: 's', ArrowDown: 's', KeyD: 'd', ArrowRight: 'd', ShiftLeft: 'shift', ShiftRight: 'shift', Space: 'space', KeyC: 'crouch', ControlLeft: 'crouch', ControlRight: 'crouch' }

export function installKeys() {
  const set = (v) => (e) => {
    if (e.target && (e.target.tagName === 'INPUT' || e.target.tagName === 'SELECT')) return
    const k = MAP[e.code]
    if (k) {
      keys[k] = v
      if (k === 'space') e.preventDefault()
    }
  }
  const down = set(true)
  const up = set(false)
  const blur = () => Object.keys(keys).forEach((k) => (keys[k] = false))
  window.addEventListener('keydown', down)
  window.addEventListener('keyup', up)
  window.addEventListener('blur', blur)
  return () => {
    window.removeEventListener('keydown', down)
    window.removeEventListener('keyup', up)
    window.removeEventListener('blur', blur)
  }
}
