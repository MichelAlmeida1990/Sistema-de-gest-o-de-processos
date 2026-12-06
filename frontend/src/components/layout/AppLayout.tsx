// Shell do sistema — desktop e mobile compartilham a MESMA navegação
// (ver components/layout/navigation.tsx): 7 itens, sem submenus.
// Visual: Figma "Sistema de Gestão de Processos — Novo Layout"
// (sidebar branca, fundo #F3F4F6, primário #1677FF).
import React, { useState } from 'react'
import { Avatar, Badge, Button, Dropdown, Input, Layout, Menu, Space, Typography } from 'antd'
import {
  ApiOutlined,
  BellOutlined,
  LogoutOutlined,
  SearchOutlined,
  SettingOutlined,
  UserOutlined,
} from '@ant-design/icons'
import { useLocation, useNavigate } from 'react-router-dom'
import { NotificationCenter } from '../NotificationCenter'
import { JustaCausaLogo } from '../JustaCausaLogo'
import { useAuth } from '../../hooks/useAuth'
import { useNotificationStore } from '../../store/notificationStore'
import { useMobile } from '../../hooks/useMobile'
import { NativeMobileLayout } from './NativeMobileLayout'
import { NAV_ITEMS, getActiveNavPath } from './navigation'

const { Header, Sider, Content } = Layout
const { Text } = Typography

const SIDER_WIDTH = 232

export const AppLayout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [notificationVisible, setNotificationVisible] = useState(false)
  const [searchValue, setSearchValue] = useState('')
  const navigate = useNavigate()
  const location = useLocation()
  const { user, logout } = useAuth()
  const { unreadCount } = useNotificationStore()
  const { mobile: isMobileDevice, loading: mobileLoading } = useMobile()

  const activePath = getActiveNavPath(location.pathname) ?? location.pathname

  const runSearch = () => {
    const q = searchValue.trim()
    navigate(q ? `/search?q=${encodeURIComponent(q)}` : '/search')
  }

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

  const roleLabel =
    user?.role === 'admin'
      ? 'Administrador'
      : user?.role === 'lawyer'
        ? 'Advogado'
        : user?.role === 'assistant'
          ? 'Assistente'
          : 'Cliente'

  // Loading state para detecção de mobile
  if (mobileLoading) {
    return (
      <Layout style={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <div style={{ textAlign: 'center' }}>
          <div style={{ fontSize: '24px', marginBottom: '16px' }}>Carregando...</div>
        </div>
      </Layout>
    )
  }

  // Mobile usa o layout nativo (header branco + barra inferior)
  if (isMobileDevice) {
    return <NativeMobileLayout>{children}</NativeMobileLayout>
  }

  return (
    <Layout style={{ minHeight: '100vh', background: '#f3f4f6' }}>
      {/* Sidebar — branca, 7 itens, sem submenus */}
      <Sider
        trigger={null}
        width={SIDER_WIDTH}
        style={{
          background: '#ffffff',
          borderRight: '1px solid #e5e7eb',
          position: 'fixed',
          left: 0,
          top: 0,
          bottom: 0,
          zIndex: 1000,
          display: 'flex',
          flexDirection: 'column',
        }}
      >
        <div style={{ padding: '20px 16px 12px', borderBottom: '1px solid #f3f4f6' }}>
          <JustaCausaLogo collapsed={false} darkMode={false} size={40} />
        </div>

        <div style={{ flex: 1, overflowY: 'auto', padding: '12px' }}>
          <Text
            style={{
              display: 'block',
              fontSize: 11,
              fontWeight: 600,
              letterSpacing: '0.08em',
              color: '#9ca3af',
              padding: '4px 12px 8px',
            }}
          >
            MENU
          </Text>
          <Menu
            mode="inline"
            selectedKeys={[activePath]}
            onClick={({ key }) => navigate(key)}
            style={{ background: 'transparent', border: 'none', fontSize: 14 }}
            items={NAV_ITEMS.map((item) => ({
              key: item.path,
              icon: item.icon,
              label: item.label,
              style: { height: 44, margin: '2px 0', borderRadius: 8, display: 'flex', alignItems: 'center' },
            }))}
          />
        </div>

        {/* Usuário logado no rodapé da sidebar */}
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: 10,
            padding: '16px',
            borderTop: '1px solid #f3f4f6',
          }}
        >
          <Avatar icon={<UserOutlined />} style={{ backgroundColor: '#1677ff', flexShrink: 0 }}>
            {user?.full_name?.charAt(0).toUpperCase()}
          </Avatar>
          <div style={{ minWidth: 0 }}>
            <Text strong style={{ display: 'block', color: '#111827', fontSize: 13, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
              {user?.full_name || 'Usuário'}
            </Text>
            <Text style={{ display: 'block', color: '#6b7280', fontSize: 12 }}>{roleLabel}</Text>
          </div>
        </div>
      </Sider>

      <Layout style={{ marginLeft: SIDER_WIDTH, background: '#f3f4f6' }}>
        <Header
          style={{
            padding: '0 24px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            gap: 16,
            position: 'fixed',
            top: 0,
            left: SIDER_WIDTH,
            right: 0,
            zIndex: 999,
            height: 64,
            lineHeight: '64px',
            background: '#ffffff',
            borderBottom: '1px solid #e5e7eb',
          }}
        >
          <Input
            placeholder="Buscar processos, clientes, tarefas..."
            prefix={<SearchOutlined style={{ color: '#9ca3af' }} />}
            value={searchValue}
            onChange={(e) => setSearchValue(e.target.value)}
            onPressEnter={runSearch}
            allowClear
            style={{ maxWidth: 420, borderRadius: 8, background: '#f3f4f6', border: 'none' }}
          />

          <Space size="middle">
            <Badge count={unreadCount} size="small">
              <Button
                type="text"
                icon={<BellOutlined />}
                onClick={() => setNotificationVisible(true)}
                aria-label="Notificações"
                style={{ fontSize: 18, color: '#111827', width: 40, height: 40 }}
              />
            </Badge>

            <Dropdown
              menu={{ items: userMenuItems, onClick: handleUserMenuClick }}
              placement="bottomRight"
              trigger={['click']}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer' }}>
                <Avatar icon={<UserOutlined />} style={{ backgroundColor: '#1677ff' }}>
                  {user?.full_name?.charAt(0).toUpperCase()}
                </Avatar>
                <div style={{ textAlign: 'left', lineHeight: 1.2 }}>
                  <Text strong style={{ display: 'block', color: '#111827', fontSize: 13 }}>
                    {user?.full_name || 'Usuário'}
                  </Text>
                  <Text style={{ display: 'block', color: '#6b7280', fontSize: 12 }}>{roleLabel}</Text>
                </div>
              </div>
            </Dropdown>
          </Space>
        </Header>

        <Content
          style={{
            marginTop: 64,
            padding: 24,
            minHeight: 'calc(100vh - 64px)',
            background: '#f3f4f6',
          }}
        >
          {children}
        </Content>
      </Layout>

      {/* Central de notificações */}
      <NotificationCenter visible={notificationVisible} onClose={() => setNotificationVisible(false)} />
    </Layout>
  )
}
