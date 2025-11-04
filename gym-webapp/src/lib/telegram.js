export function tg() {
  try {
    return window.Telegram?.WebApp
  } catch {
    return undefined
  }
}

function applyThemeVars(vars = {}) {
  const root = document.documentElement
  Object.entries(vars).forEach(([k, v]) => {
    if (v) root.style.setProperty(`--${k}`, v)
  })
}

export function applyThemeFromTelegram() {
  const t = tg()
  const p = t?.themeParams || {}
  // Маппим параметры Telegram к CSS-переменным
  const cssVars = {
    'bg': p.bg_color,
    'text': p.text_color,
    'hint': p.hint_color,
    'link': p.link_color,
    'primary': p.button_color,
    'primary-contrast': p.button_text_color,
    'card': p.secondary_bg_color || p.bg_color,
    'border': 'rgba(255,255,255,0.12)'
  }
  applyThemeVars(cssVars)
}

export function initWebApp() {
  const t = tg()
  try {
    t?.ready()
    t?.expand()
    applyThemeFromTelegram()
    t?.onEvent?.('themeChanged', applyThemeFromTelegram)
  } catch {}
}

export function sendData(payload) {
  const t = tg()
  try {
    t?.sendData(JSON.stringify(payload))
    return true
  } catch {
    alert('WebApp недоступен. Откройте страницу внутри Telegram.')
    return false
  }
}