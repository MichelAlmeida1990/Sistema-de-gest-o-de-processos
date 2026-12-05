# Gestor Jurídico - Sistema Jurídico Inteligente

Sistema web robusto para controle de processos e gestão de cálculos, com integração à API DataJud (CNJ).

## 🎯 Funcionalidades

- ✅ Sistema de autenticação completo com 2FA
- ✅ Integração com API DataJud (CNJ) 
- ✅ Gestão completa de processos judiciais
- ✅ Sistema avançado de tarefas e prazos
- ✅ **NOVO**: Relatórios PDF profissionais
- ✅ **NOVO**: Sistema de email automático
- ✅ **NOVO**: Notificações em tempo real
- ✅ **NOVO**: Dashboard com dados reais
- ✅ Upload e gestão de arquivos
- ✅ Interface moderna e responsiva
- ✅ Testes automatizados

## 🛠️ Stack Tecnológica

### Backend
- **FastAPI** (Python 3.11+)
- **PostgreSQL** (Banco principal)
- **Redis** (Cache)
- **SQLAlchemy** (ORM)
- **JWT** (Autenticação)

### Frontend
- **React 18** + **TypeScript**
- **Ant Design** (UI Components)
- **Vite** (Build Tool)
- **Axios** (HTTP Client)

### Infraestrutura
- **Docker** + **Docker Compose**
- **Railway** (Deploy)
- **GitHub Actions** (CI/CD)

## 🚀 Como Executar

### Pré-requisitos
- Docker Desktop
- Git

### Desenvolvimento Local

1. **Clone o repositório**
```bash
git clone <url-do-repositorio>
cd sistema-gestao-processos
```

2. **Execute com Docker**
```bash
docker-compose up -d
```

3. **Acesse a aplicação**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- Docs API: http://localhost:8000/docs

## 🔐 Primeiro acesso (segurança)

Não existem mais contas padrão nem senhas publicadas. Para o primeiro acesso:

1. **Defina a `SECRET_KEY`** em todos os ambientes (sem ela a aplicação nem inicializa):
   ```bash
   openssl rand -hex 32
   ```
2. **Crie o primeiro administrador** fora da aplicação (o sistema não cria nenhum usuário sozinho):
   ```bash
   ADMIN_EMAIL=voce@escritorio.com ADMIN_PASSWORD='senha-forte-gerada' python backend/create_admin.py
   ```

As credenciais de teste antigas (`admin@sistema.com` / `123456`, `demo@demo.com` / `demo123`) foram removidas: se já rodaram em algum ambiente, troque-as e revogue os tokens emitidos com o segredo antigo.

## 📊 Status do Projeto

**Implementado**: ~98% ✅  
**Funcional**: 100% ✅

### Funcionalidades Principais:
- ✅ **Autenticação**: Login/logout + 2FA
- ✅ **Dashboard**: Dados reais e métricas
- ✅ **Processos**: CRUD completo (dados de exemplo)
- ✅ **Tarefas**: Gestão completa com Kanban
- ✅ **Relatórios**: PDF profissionais
- ✅ **Email**: Sistema automático
- ✅ **Arquivos**: Upload e download
- ✅ **Timeline**: Histórico de eventos
- ✅ **DataJud**: Integração CNJ
- ✅ **Segurança**: JWT + Rate limiting

### Variáveis de Ambiente

Copie o arquivo `.env.example` para `.env` e configure:

```bash
cp .env.example .env
```

## 📁 Estrutura do Projeto

```
├── backend/                 # API FastAPI
│   ├── app/
│   │   ├── api/            # Rotas da API
│   │   ├── core/           # Configurações
│   │   ├── models/         # Modelos do banco
│   │   ├── schemas/        # Schemas Pydantic
│   │   ├── services/       # Lógica de negócio
│   │   └── utils/          # Utilitários
│   ├── tests/              # Testes
│   └── requirements.txt    # Dependências Python
├── frontend/               # App React
│   ├── src/
│   │   ├── components/     # Componentes React
│   │   ├── pages/          # Páginas
│   │   ├── services/       # Serviços API
│   │   ├── store/          # Estado global
│   │   └── types/          # Tipos TypeScript
│   └── package.json        # Dependências Node
├── docs/                   # Documentação
│   ├── COMO_TESTAR_SISTEMA.md
│   ├── GUIA-FUNCIONALIDADES.md
│   └── ... (ver docs/INDEX.md)
├── scripts/                # Scripts de automação
├── docker-compose.yml      # Orquestração Docker
├── .env.example           # Exemplo de variáveis
└── README.md              # Este arquivo
```

## 📚 Documentação

Toda a documentação está na pasta `docs/`:

- **[Como Testar o Sistema](docs/COMO_TESTAR_SISTEMA.md)** - Guia completo de testes
- **[Guia de Funcionalidades](docs/GUIA-FUNCIONALIDADES.md)** - Funcionalidades do sistema
- **[Guia Hugging Face](docs/GUIA_HUGGINGFACE.md)** - Configuração de IA
- **[Roadmap](docs/ROADMAP-MELHORIAS.md)** - Melhorias planejadas
- **[Deploy](docs/)** - Guias de deploy (PythonAnywhere, Render, Netlify)

Ver [docs/INDEX.md](docs/INDEX.md) para lista completa.

## 🔧 Comandos Úteis

### Backend
```bash
# Instalar dependências
pip install -r backend/requirements.txt

# Executar migrações
cd backend && alembic upgrade head

# Executar testes
cd backend && pytest
```

### Frontend
```bash
# Instalar dependências
cd frontend && npm install

# Executar em desenvolvimento
cd frontend && npm run dev

# Build para produção
cd frontend && npm run build
```

## 📊 Deploy

### 🚀 PythonAnywhere (Recomendado - Gratuito)

O projeto está configurado para deploy no PythonAnywhere:

1. **Acesse**: https://www.pythonanywhere.com
2. **Crie conta gratuita** (3 meses de CPU time)
3. **Clone**: `git clone https://github.com/MichelAlmeida1990/Sistema-de-gest-o-de-processos.git`
4. **Instale**: `pip3.10 install --user -r pythonanywhere_requirements.txt`
5. **Configure**: Web app com `pythonanywhere_wsgi.py`
6. **Deploy**: Funcionando! 🎉

#### Vantagens:
- ✅ **Gratuito** - 3 meses de CPU time
- ✅ **Python nativo** - Sem Docker, sem problemas
- ✅ **Domínio gratuito** - `seuusuario.pythonanywhere.com`
- ✅ **SQLite incluído** - Banco gratuito
- ✅ **Deploy simples** - Git clone + pip install

### 🔧 Outras Opções

- **Docker Local**: Use `docker-compose.yml` para desenvolvimento

## 🔒 Segurança

- ✅ Autenticação JWT
- ✅ 2FA com TOTP
- ✅ Criptografia de dados
- ✅ Rate limiting
- ✅ Validação de entrada
- ✅ Logs de auditoria
- ✅ Conformidade LGPD

## 📝 Licença

Este projeto é proprietário e confidencial.

## 👥 Suporte

Para suporte técnico, entre em contato com a equipe de desenvolvimento.


