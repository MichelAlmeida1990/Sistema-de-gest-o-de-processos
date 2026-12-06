// Barra inferior do mobile — as mesmas 7 seções do desktop:
// 4 itens diretos + "Mais", que abre a lista completa (ver Figma mobile).
import React, { useState } from 'react'
import { Avatar, Drawer, List, Typography } from 'antd'
import {
  ApiOutlined,
  BellOutlined,
  EllipsisOutlined,
  LogoutOutlined,
  SettingOutlined,
  UserOutlined,
} from '@ant-design/icons'
import { useLocation, useNavigate } from 'react-router-dom'
import { BOTTOM_NAV_ITEMS, NAV_ITEMS, getActiveNavPath } from './navigation'
import { useAuth } from '../../hooks/useAuth'

const { Text } = Typography

export const MobileBottomNav: React.FC = () => {
  const [maisVisible, setMaisVisible] = useState(false)
  const navigate = useNavigate()
  const location = useLocation()
  const { user, logout } = useAuth()
  const activePath = getActiveNavPath(location.pathname)

  const go = (path: string) => {
    setMaisVisible(false)
    navigate(path)
  }

  const itemStyle = (active: boolean): React.CSSProperties => ({
    flex: 1,
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 2,
    background: 'none',
    border: 'none',
    cursor: 'pointer',
    color: active ? '#1677ff' : '#6b7280',
    fontSize: 11,
    fontWeight: active ? 600 : 400,
    padding: '6px 0 8px',
  })

  return (
    <>
      <nav
        style={{
          position: 'fixed',
          left: 0,
          right: 0,
          bottom: 0,
          zIndex: 1000,
          height: 64,
          background: '#ffffff',
          borderTop: '1px solid #e5e7eb',
          display: 'flex',
          alignItems: 'stretch',
          paddingBottom: 'env(safe-area-inset-bottom)',
        }}
      >
        {BOTTOM_NAV_ITEMS.map((item) => (
          <button
            key={item.key}
            type="button"
            onClick={() => go(item.path)}
            style={itemStyle(activePath === item.path)}
          >
            <span style={{ fontSize: 22, lineHeight: 1 }}>{item.icon}</span>
            <span style={{ whiteSpace: 'nowrap' }}>{item.label.split(' ')[0]}</span>
          </button>
        ))}
        <button
          type="button"
          onClick={() => setMaisVisible(true)}
          style={itemStyle(maisVisible)}
          aria-label="Mais seções"
        >
          <span style={{ fontSize: 22, lineHeight: 1 }}>
            <EllipsisOutlined />
          </span>
          <span>Mais</span>
        </button>
      </nav>

      <Drawer
        title="Todas as seções"
        placement="bottom"
        height="auto"
        open={maisVisible}
        onClose={() => setMaisVisible(false)}
        styles={{ body: { padding: '8px 0 calc(16px + env(safe-area-inset-bottom))' } }}
      >
        <List
          dataSource={NAV_ITEMS}
          renderItem={(item) => {
            const active = activePath === item.path
            return (
              <List.Item
                onClick={() => go(item.path)}
                style={{
                  padding: '14px 20px',
                  cursor: 'pointer',
                  background: active ? '#e6f4ff' : 'transparent',
                }}
              >
                <span style={{ color: active ? '#1677ff' : '#111827', fontSize: 18, marginRight: 12 }}>
                  {item.icon}
                </span>
                <Text strong={active} style={{ color: active ? '#1677ff' : '#111827' }}>
                  {item.label}
                </Text>
              </List.Item>
            )
          }}
        />
        <List
          style={{ borderTop: '1px solid #e5e7eb', marginTop: 8 }}
          dataSource={[
            { key: 'notifications', label: 'Notificações', icon: <BellOutlined />, path: '/notifications', show: true },
            { key: 'admin', label: 'Admin', icon: <SettingOutlined />, path: '/admin', show: user?.role === 'admin' },
            { key: 'rdstation', label: 'Integrações (RD Station)', icon: <ApiOutlined />, path: '/rdstation', show: true },
          ].filter((item) => item.show)}
          renderItem={(item) => (
            <List.Item onClick={() => go(item.path)} style={{ padding: '14px 20px', cursor: 'pointer' }}>
              <span style={{ color: '#111827', fontSize: 18, marginRight: 12 }}>{item.icon}</span>
              <Text style={{ color: '#111827' }}>{item.label}</Text>
            </List.Item>
          )}
        />
        <div style={{ padding: '16px 20px 0', display: 'flex', alignItems: 'center', gap: 12 }}>
          <Avatar icon={<UserOutlined />} style={{ backgroundColor: '#1677ff' }}>
            {user?.full_name?.charAt(0).toUpperCase()}
          </Avatar>
          <div style={{ flex: 1 }}>
            <Text strong style={{ display: 'block', color: '#111827' }}>
              {user?.full_name || 'Usuário'}
            </Text>
            <Text style={{ color: '#6b7280', fontSize: 12 }}>
              {user?.role === 'admin'
                ? 'Admin'
                : user?.role === 'lawyer'
                  ? 'Advogado'
                  : user?.role === 'assistant'
                    ? 'Assistente'
                    : 'Cliente'}
            </Text>
          </div>
          <button
            type="button"
            onClick={() => {
              setMaisVisible(false)
              logout()
            }}
            style={{
              background: 'none',
              border: 'none',
              cursor: 'pointer',
              color: '#ff4d4f',
              fontSize: 14,
              display: 'flex',
              alignItems: 'center',
              gap: 6,
            }}
          >
            <LogoutOutlined /> Sair
          </button>
        </div>
      </Drawer>
    </>
  )
}
