import React from 'react'
import { createRoot } from 'react-dom/client'
import App from './App'
import './styles/app.css'

// Inventario de fotos y videos de la visita (Referencias). Se carga antes de iniciar la interfaz; si falta,
// el simulador funciona igual sin el visor de referencias.
async function loadVisitMedia() {
  try {
    const r = await fetch('./inventario-visita.json')
    if (r.ok) window.__visitMedia = await r.json()
  } catch (e) {
    /* sin inventario */
  }
  if (!Array.isArray(window.__visitMedia)) window.__visitMedia = []
  if (typeof window.__visitAsset !== 'function') window.__visitAsset = (p) => p
}

loadVisitMedia().then(() => createRoot(document.getElementById('root')).render(<App />))
