import React from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider, useAuth } from './hooks/useAuth'
import { LoadingSpinner } from './components/LoadingSpinner'
import { useMobile } from './hooks/useMobile'

// Páginas
import { LoginPage } from './pages/LoginPage'
import { DashboardPage } from './pages/DashboardPage'
import { ProcessesPage } from './pages/ProcessesPage'
import { TasksPage } from './pages/TasksPage'
import { FinancialPage } from './pages/FinancialPage'
import { TimelinePage } from './pages/TimelinePage'
import { FileManagerPage } from './pages/FileManagerPage'
import { ReportsPage } from './pages/ReportsPage'
import { AdminPage } from './pages/AdminPage'
import { NotificationsPage } from './pages/NotificationsPage'
import { SearchPage } from './pages/SearchPage'
import { FunnelPage } from './pages/FunnelPage'
import { RDStationPage } from './pages/RDStationPage'
import { NotFoundPage } from './pages/NotFoundPage'
import { DeadlineCalculatorPage } from './pages/DeadlineCalculatorPage'
import { InteligenciaPage } from './pages/InteligenciaPage'

// Componentes de Layout
import { AppLayout } from './components/layout/AppLayout'

// Rotas únicas — as MESMAS no desktop e no mobile. Antes eram dois blocos
// duplicados e o mobile tinha 4 rotas a menos (Precatórios, Calculadora de
// Prazos, Diagnóstico e Jurisprudência caíam em 404 no celular).
function AppRoutes() {
  return (
    <Routes>
      {/* Rotas principais — as 7 seções do menu */}
      <Route path="/" element={<Navigate to="/dashboard" replace />} />
      <Route path="/dashboard" element={<DashboardPage />} />
      <Route path="/processes" element={<ProcessesPage />} />
      <Route path="/tasks" element={<TasksPage />} />
      <Route path="/files" element={<FileManagerPage />} />
      <Route path="/financial" element={<FinancialPage />} />
      <Route path="/legal-diagnosis" element={<InteligenciaPage />} />
      <Route path="/reports" element={<ReportsPage />} />

      {/* Rotas fora do menu principal, mas alcançáveis */}
      <Route path="/timeline" element={<TimelinePage />} />
      <Route path="/notifications" element={<NotificationsPage />} />
      <Route path="/search" element={<SearchPage />} />
      <Route path="/funnel" element={<FunnelPage />} />
      <Route path="/rdstation" element={<RDStationPage />} />
      <Route path="/admin" element={<AdminPage />} />
      <Route path="/deadline-calculator" element={<DeadlineCalculatorPage />} />

      {/* Rotas antigas das páginas fundidas — redirecionam, nunca 404 */}
      <Route path="/kanban" element={<Navigate to="/tasks?visao=kanban" replace />} />
      <Route path="/precatorios" element={<Navigate to="/financial?aba=precatorios" replace />} />
      <Route path="/deliveries" element={<Navigate to="/files?aba=entregas" replace />} />
      <Route path="/jurisprudence" element={<Navigate to="/legal-diagnosis?aba=jurisprudencia" replace />} />

      {/* Rota de fallback */}
      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  )
}

function AppContent() {
  const { user, isLoading } = useAuth()
  const { mobile, loading: mobileLoading } = useMobile()

  // Loading para detecção de mobile
  if (mobileLoading) {
    return <LoadingSpinner />
  }

  // Em mobile, mostrar login se não autenticado, senão mostrar app
  if (mobile) {
    // Se não estiver autenticado, mostrar página de login
    if (!user) {
      return (
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="*" element={<Navigate to="/login" replace />} />
        </Routes>
      )
    }

    // Se estiver autenticado, mostrar aplicação
    return (
      <AppLayout>
        <AppRoutes />
      </AppLayout>
    )
  }

  // Em desktop, manter autenticação normal
  if (isLoading) {
    return <LoadingSpinner />
  }

  // Se não estiver autenticado, mostrar página de login
  if (!user) {
    return (
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="*" element={<Navigate to="/login" replace />} />
      </Routes>
    )
  }

  // Se estiver autenticado, mostrar aplicação principal
  return (
    <AppLayout>
      <AppRoutes />
    </AppLayout>
  )
}

function App() {
  return (
    <AuthProvider>
      <AppContent />
    </AuthProvider>
  )
}

export default App
