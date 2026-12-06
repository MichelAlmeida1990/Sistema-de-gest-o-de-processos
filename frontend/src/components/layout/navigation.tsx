// Navegação única do sistema — uma única fonte de verdade usada pelo
// sidebar do desktop e pela navegação inferior do mobile.
// 7 itens de nível superior, sem submenus (ver layout-analise.md §3.1).
import React from 'react'
import {
  HomeOutlined,
  FileTextOutlined,
  CheckSquareOutlined,
  FolderOutlined,
  DollarOutlined,
  BulbOutlined,
  BarChartOutlined,
} from '@ant-design/icons'

export interface NavItem {
  key: string
  path: string
  label: string
  icon: React.ReactNode
}

export const NAV_ITEMS: NavItem[] = [
  { key: 'inicio', path: '/dashboard', label: 'Início', icon: <HomeOutlined /> },
  { key: 'processos', path: '/processes', label: 'Processos', icon: <FileTextOutlined /> },
  { key: 'tarefas', path: '/tasks', label: 'Tarefas e Prazos', icon: <CheckSquareOutlined /> },
  { key: 'arquivos', path: '/files', label: 'Arquivos e Entregas', icon: <FolderOutlined /> },
  { key: 'financeiro', path: '/financial', label: 'Financeiro', icon: <DollarOutlined /> },
  { key: 'inteligencia', path: '/legal-diagnosis', label: 'Inteligência', icon: <BulbOutlined /> },
  { key: 'relatorios', path: '/reports', label: 'Relatórios', icon: <BarChartOutlined /> },
]

// Itens da barra inferior do mobile: 4 seções + "Mais" (que abre a lista
// completa das 7 seções + itens de sistema).
export const BOTTOM_NAV_ITEMS: NavItem[] = [
  NAV_ITEMS[0], // Início
  NAV_ITEMS[1], // Processos
  NAV_ITEMS[2], // Tarefas e Prazos
  NAV_ITEMS[4], // Financeiro
]

// Mapeia a rota atual para o item de menu que deve aparecer ativo,
// incluindo rotas legadas/fundidas que não estão mais no menu.
export function getActiveNavPath(pathname: string): string | null {
  if (pathname === '/dashboard') return '/dashboard'
  if (
    pathname === '/processes' ||
    pathname.startsWith('/processes/') ||
    pathname === '/funnel' ||
    pathname === '/timeline' ||
    pathname === '/search'
  ) {
    return '/processes'
  }
  if (
    pathname === '/tasks' ||
    pathname === '/kanban' ||
    pathname === '/deadline-calculator'
  ) {
    return '/tasks'
  }
  if (pathname === '/files' || pathname === '/deliveries') return '/files'
  if (pathname === '/financial' || pathname === '/precatorios') return '/financial'
  if (pathname === '/legal-diagnosis' || pathname === '/jurisprudence') {
    return '/legal-diagnosis'
  }
  if (pathname === '/reports') return '/reports'
  return null
}
