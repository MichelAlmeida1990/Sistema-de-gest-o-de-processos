// ===========================================
// POLLING DE NOTIFICAÇÕES (substituto do WebSocket)
// ===========================================
// Em produção serverless não há conexão persistente, então o
// WebSocket é desligado (VITE_ENABLE_WEBSOCKET=false) e as
// notificações chegam por polling de GET /api/v1/notifications
// a cada 60 s. Só ativa quando há usuário logado E o WebSocket
// está desligado; em desenvolvimento local com WebSocket ligado,
// este hook não faz nada.
//
// Limitação conhecida: o NotificationCenter ainda nasce com 4
// notificações mockadas no store (dado fabricado pré-existente);
// este hook apenas ADICIONA as reais, sem remover os mocks.

import { useEffect, useRef } from 'react'
import config from '../config/env'
import { useAuth } from './useAuth'
import { notificationService } from '../services/notificationService'
import { useNotificationStore } from '../store/notificationStore'

const POLL_INTERVAL_MS = 60_000

// Formato real da resposta do backend (NotificationList).
interface ApiNotification {
  id: number
  title: string
  message: string
  notification_type: string
  status: string
  action_url?: string | null
  created_at: string
}

type MappedKind = {
  type: 'info' | 'success' | 'warning' | 'error'
  category: 'task' | 'process' | 'system' | 'deadline' | 'payment'
}

function mapKind(n: ApiNotification): MappedKind {
  switch (n.notification_type) {
    case 'task_assigned':
      return { type: 'info', category: 'task' }
    case 'task_due':
      return { type: 'warning', category: 'deadline' }
    case 'process_updated':
      return { type: 'info', category: 'process' }
    case 'file_uploaded':
      return { type: 'success', category: 'process' }
    case 'system_maintenance':
      return { type: 'warning', category: 'system' }
    case 'success':
      return { type: 'success', category: 'system' }
    case 'warning':
      return { type: 'warning', category: 'system' }
    case 'error':
      return { type: 'error', category: 'system' }
    default:
      return { type: 'info', category: 'system' }
  }
}

export function useNotificationsPolling() {
  const { user } = useAuth()
  const seenRef = useRef<Set<string>>(new Set())

  useEffect(() => {
    if (!user || config.FEATURES.ENABLE_WEBSOCKET) {
      return
    }

    let cancelled = false

    const poll = async () => {
      try {
        const data = (await notificationService.getNotifications(
          { status: 'unread' },
          1,
          20
        )) as unknown as { notifications: ApiNotification[] }
        if (cancelled || !data?.notifications) {
          return
        }
        const store = useNotificationStore.getState()
        for (const n of data.notifications) {
          const key = `api-${n.id}`
          if (seenRef.current.has(key)) {
            continue
          }
          seenRef.current.add(key)
          const { type, category } = mapKind(n)
          store.addNotification({
            type,
            title: n.title,
            message: n.message,
            priority: 'medium',
            category,
            actionUrl: n.action_url || undefined,
            metadata: { apiId: n.id },
          })
        }
      } catch (error) {
        // Polling é best-effort: falhar uma rodada não pode quebrar
        // a página; a próxima tentativa acontece em 60 s.
        console.warn('Polling de notificações falhou:', error)
      }
    }

    poll()
    const intervalId = window.setInterval(poll, POLL_INTERVAL_MS)
    return () => {
      cancelled = true
      window.clearInterval(intervalId)
    }
  }, [user])
}
