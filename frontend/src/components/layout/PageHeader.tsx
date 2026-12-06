// Cabeçalho de página compartilhado — um único padrão para todas as
// páginas (ver layout-analise.md §3.2 e Figma "Novo Layout"):
// [ Título ]                              [ ação principal ]
// [ descrição curta em 1 linha ]
// [ filtros / abas da página, se houver ]
import React from 'react'
import { Breadcrumb, Col, Row, Typography } from 'antd'
import { Link } from 'react-router-dom'

const { Title, Text } = Typography

export interface BreadcrumbItem {
  label: string
  path?: string
}

interface PageHeaderProps {
  title: React.ReactNode
  description?: string
  breadcrumb?: BreadcrumbItem[]
  extra?: React.ReactNode
  children?: React.ReactNode
}

export const PageHeader: React.FC<PageHeaderProps> = ({
  title,
  description,
  breadcrumb,
  extra,
  children,
}) => {
  return (
    <div style={{ marginBottom: 24 }}>
      {breadcrumb && breadcrumb.length > 0 && (
        <Breadcrumb
          style={{ marginBottom: 8 }}
          items={breadcrumb.map((item) =>
            item.path
              ? { title: <Link to={item.path}>{item.label}</Link> }
              : { title: item.label },
          )}
        />
      )}
      <Row justify="space-between" align="middle" gutter={[16, 16]}>
        <Col>
          <Title
            level={2}
            style={{ margin: 0, color: '#111827', fontSize: 28, fontWeight: 600 }}
          >
            {title}
          </Title>
          {description && (
            <Text style={{ color: '#6b7280', fontSize: 15, display: 'block', marginTop: 4 }}>
              {description}
            </Text>
          )}
        </Col>
        {extra && (
          <Col>
            <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>{extra}</div>
          </Col>
        )}
      </Row>
      {children && <div style={{ marginTop: 16 }}>{children}</div>}
    </div>
  )
}
