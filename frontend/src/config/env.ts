// ===========================================
// CONFIGURAÇÕES DE AMBIENTE
// ===========================================
// A URL da API vem de VITE_API_URL (definida na Vercel em produção).
// Em desenvolvimento, o fallback é o backend local. Em produção NÃO
// há fallback silencioso para localhost: se VITE_API_URL não estiver
// definida, usa-se a mesma origem (/api/v1) — que só funciona se o
// projeto do front tiver um rewrite /api/* para o projeto da API
// (ver docs/DEPLOY_GRATUITO.md) — e um aviso é logado no console.

const isDev = import.meta.env.MODE === 'development'

const apiBaseUrl =
  import.meta.env.VITE_API_URL ||
  import.meta.env.VITE_API_BASE_URL ||
  (isDev ? 'http://localhost:8000/api/v1' : `${window.location.origin}/api/v1`)

if (!isDev && !import.meta.env.VITE_API_URL && !import.meta.env.VITE_API_BASE_URL) {
  console.error(
    '[config] VITE_API_URL não definida em produção. ' +
      'Configure-a na Vercel com a URL do projeto da API ' +
      '(ex.: https://gestao-processos-api.vercel.app/api/v1).'
  )
}

export const config = {
  // API
  API_BASE_URL: apiBaseUrl,

  // App
  APP_NAME: import.meta.env.VITE_APP_NAME || 'Sistema de Gestão de Processos',
  APP_VERSION: import.meta.env.VITE_APP_VERSION || '1.0.0',
  APP_ENV: import.meta.env.VITE_APP_ENV || import.meta.env.MODE || 'development',

  // Debug
  DEBUG: import.meta.env.VITE_DEBUG === 'true' || import.meta.env.MODE === 'development',

  // URLs
  FRONTEND_URL: import.meta.env.VITE_FRONTEND_URL || window.location.origin,

  // WebSocket (ajustável para produção)
  // Derivado da URL da API; sem valor próprio em dev, aponta para o
  // backend local. Em produção o WebSocket é desligado por padrão
  // (VITE_ENABLE_WEBSOCKET=false) — ver useNotificationsPolling.
  WS_URL:
    import.meta.env.VITE_WS_URL ||
    apiBaseUrl.replace(/^http/, 'ws'),

  // Features (podem ser desabilitadas via env vars)
  FEATURES: {
    ENABLE_2FA: import.meta.env.VITE_ENABLE_2FA !== 'false',
    ENABLE_NOTIFICATIONS: import.meta.env.VITE_ENABLE_NOTIFICATIONS !== 'false',
    ENABLE_FILE_UPLOAD: import.meta.env.VITE_ENABLE_FILE_UPLOAD !== 'false',
    ENABLE_REPORTS: import.meta.env.VITE_ENABLE_REPORTS !== 'false',
    ENABLE_TIMELINE: import.meta.env.VITE_ENABLE_TIMELINE !== 'false',
    ENABLE_WEBSOCKET: import.meta.env.VITE_ENABLE_WEBSOCKET !== 'false'
  }
}

// Função helper para obter URL da API
export function getApiUrl(): string {
  return config.API_BASE_URL
}

export default config
