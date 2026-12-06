// Layout mobile — header branco + barra inferior com as mesmas 7 seções
// do desktop (ver Figma "Novo Layout" mobile e MobileBottomNav).
// Sem menu de emojis, sem letreiro, sem modo escuro falso.
import React from 'react'
import { Avatar, Badge, Dropdown } from 'antd'
import { ApiOutlined, BellOutlined, LogoutOutlined, SettingOutlined, UserOutlined } from '@ant-design/icons'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../../hooks/useAuth'
import { useNotificationStore } from '../../store/notificationStore'
import { MobileBottomNav } from './MobileBottomNav'

interface NativeMobileLayoutProps {
  children: React.ReactNode
}

export const NativeMobileLayout: React.FC<NativeMobileLayoutProps> = ({ children }) => {
  const navigate = useNavigate()
  const { user, logout } = useAuth()
  const { unreadCount } = useNotificationStore()

  const userMenuItems = [
    ...(user?.role === 'admin'
      ? [{ key: 'admin', icon: <SettingOutlined />, label: 'Admin' }]
      : []),
    { key: 'rdstation', icon: <ApiOutlined />, label: 'Integrações (RD Station)' },
    { type: 'divider' as const },
    { key: 'logout', icon: <LogoutOutlined />, label: 'Sair' },
  ]

  const handleUserMenuClick = ({ key }: { key: string }) => {
    if (key === 'admin') navigate('/admin')
    else if (key === 'rdstation') navigate('/rdstation')
    else if (key === 'logout') logout()
  }

  return (
    <div style={{ minHeight: '100vh', background: '#f3f4f6' }}>
      {/* Header mobile */}
      <header
        style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          zIndex: 1000,
          height: 56,
          background: '#ffffff',
          borderBottom: '1px solid #e5e7eb',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          padding: '0 16px',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <span
            style={{
              width: 32,
              height: 32,
              borderRadius: 8,
              background: '#1677ff',
              color: '#ffffff',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontSize: 18,
              fontWeight: 700,
            }}
          >
            G
          </span>
          <span style={{ color: '#111827', fontSize: 16, fontWeight: 600 }}>Gestão de Processos</span>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <Badge count={unreadCount} size="small">
            <button
              type="button"
              onClick={() => navigate('/notifications')}
              aria-label="Notificações"
              style={{
                background: 'none',
                border: 'none',
                cursor: 'pointer',
                color: '#111827',
                fontSize: 18,
                display: 'flex',
                alignItems: 'center',
              }}
            >
              <BellOutlined />
            </button>
          </Badge>
          <Dropdown
            menu={{ items: userMenuItems, onClick: handleUserMenuClick }}
            placement="bottomRight"
            trigger={['click']}
          >
            <Avatar
              icon={<UserOutlined />}
              size={32}
              style={{ backgroundColor: '#1677ff', cursor: 'pointer' }}
            >
              {user?.full_name?.charAt(0).toUpperCase()}
            </Avatar>
          </Dropdown>
        </div>
      </header>

      {/* Conteúdo — espaço extra embaixo para a barra de navegação */}
      <main style={{ padding: '72px 16px 88px', minHeight: '100vh' }}>{children}</main>

      <MobileBottomNav />
    </div>
  )
}
