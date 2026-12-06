// Inteligência — Diagnóstico Jurídico + Jurisprudência fundidos em uma
// única página com abas (antes eram duas rotas separadas).
// A aba é selecionada pela query `?aba=jurisprudencia`.
import React from 'react'
import { Tabs } from 'antd'
import { useSearchParams } from 'react-router-dom'
import { PageHeader } from '../components/layout/PageHeader'
import { LegalDiagnosisPage } from './LegalDiagnosisPage'
import { JurisprudencePage } from './JurisprudencePage'

export const InteligenciaPage: React.FC = () => {
  const [searchParams, setSearchParams] = useSearchParams()
  const activeTab =
    searchParams.get('aba') === 'jurisprudencia' ? 'jurisprudencia' : 'diagnostico'

  return (
    <div>
      <PageHeader
        title="Inteligência"
        description="Diagnóstico jurídico e jurisprudência em um só lugar"
        breadcrumb={[
          { label: 'Início', path: '/dashboard' },
          { label: 'Inteligência' },
        ]}
      />
      <Tabs
        activeKey={activeTab}
        onChange={(key) =>
          setSearchParams(key === 'diagnostico' ? {} : { aba: key }, { replace: true })
        }
        items={[
          {
            key: 'diagnostico',
            label: 'Diagnóstico Jurídico',
            children: <LegalDiagnosisPage />,
          },
          {
            key: 'jurisprudencia',
            label: 'Jurisprudência',
            children: <JurisprudencePage embedded />,
          },
        ]}
      />
    </div>
  )
}
