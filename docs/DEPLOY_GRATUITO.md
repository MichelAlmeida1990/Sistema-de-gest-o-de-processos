# Deploy gratuito sem Docker — Sistema de Gestão de Processos

**Arquitetura:** front React já na Vercel + API FastAPI como Python
Functions na Vercel (Hobby) + Postgres no Neon (Free) + uploads no
Supabase Storage (Free) + Vercel Cron 1×/dia para o job de prazos.

**Custo:** R$ 0, sem cartão, sem Docker, sem servidor sempre ligado.
**Ressalva comercial:** o Vercel Hobby é só para uso pessoal/não
comercial. Se o escritório cobrar dos clientes pelo uso do sistema,
o degrau mínimo honesto é Vercel Pro (US$ 20/mês) + Neon Launch.
Decidir isso antes de colocar clientes reais.

**Ordem de merge:** este PR é baseado na `main` e conflita com o
PR #1 (auth) em `main.py` (e possivelmente em `config.py`). Ao
resolver, manter AS DUAS mudanças: sem seed de admin/demo (PR #1)
e sem `create_all` no boot (este PR). O `SECRET_KEY` sem default
vem do PR #1 — este PR não mexe nisso.

---

## 1. O que mudou neste PR

| Passo | Mudança |
|---|---|
| 1. Deps enxutas | `backend/requirements-deploy.txt` (novo) — só o que `backend/app` importa. Fora: torch, transformers, spacy, nltk, celery, redis, schedule, sentry, testes/lint, uvicorn. `requirements.txt` na raiz só aponta para ele (a Vercel instala a partir da raiz). `backend/requirements.txt` continua como está para dev local. |
| 2. Entrada Vercel | `api/index.py` (Mangum, `lifespan="off"`) + `vercel.json` (rewrite `/api/*` → função; cron `0 8 * * *` → `POST /api/v1/deadlines/check`; `maxDuration: 300`) + `.vercelignore` (fora: `.history/` — 87% do repo —, `frontend/`, `docs/`, testes, `uploads/`). |
| 3. Banco | `config.py`: produção sem `DATABASE_URL` agora **falha no boot** com erro claro (antes caía silenciosamente para SQLite). `database.py`: `NullPool` na Vercel ou com URL de pooler (PgBouncer). |
| 4. Alembic | `backend/alembic.ini` + `alembic/env.py` + `alembic/versions/0001_baseline.py` — a baseline cria exatamente o schema que o `create_all` criava. `main.py`: fim do `create_all` e do seed no boot (o seed já saía no PR #1; aqui some o `create_all`); o boot só verifica a saúde do banco. |
| 5. Uploads | Novo `backend/app/services/storage.py` (Supabase Storage). `files.py`: com Supabase configurado, upload vai para o bucket e `file_path` guarda a chave do objeto; download redireciona para URL assinada (1 h); delete remove do bucket. Sem Supabase, comportamento de disco local (dev) — nada muda localmente. |
| 6. WebSocket → polling | `websocket.py`: em produção o endpoint fecha com 1008 e os endpoints `/test/*` respondem 410; dev local intacto. Front: `useAuth` só conecta quando `VITE_ENABLE_WEBSOCKET` é true; `websocketService` usa `config.WS_URL`; novo `hooks/useNotificationsPolling.ts` (polling de `GET /notifications` a cada 60 s) ligado no `AppLayout`. |
| 7. URLs do front | Todas as URLs fixas removidas (`localhost:8000`, `192.168.0.16`): `LoginPage`, `useAuth`, `TwoFactorLogin`, `TwoFactorSetup`, `FunnelPage`, `ProcessesPage`, `services/auth` usam `getApiUrl()`. `env.ts`: em produção não há fallback para localhost (usa mesma origem + erro no console se `VITE_API_URL` faltar). `api.ts`: removidos os headers falsos `X-Forwarded-For` / `X-Real-IP: 192.168.0.16`. |
| 8. Segredos | `config.py`: o default hardcoded da `DATAJUD_API_KEY` foi removido (só env; revogar a chave antiga no CNJ — PR #1). Novos settings: `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`, `SUPABASE_STORAGE_BUCKET`, `CRON_SECRET`. `.env.example` completo. |
| 9. Job de prazos | `POST /api/v1/deadlines/check` (stub): exige `Authorization: Bearer <CRON_SECRET>` (ou `X-Cron-Secret`), responde 503 sem `CRON_SECRET` e **501 até o P0-05 existir** (não há modelo `Deadline` nem produtores de notificação — o cron não tem o que verificar ainda). |
| 10. Deploy | Este documento + smoke test abaixo. |

## 2. Passo a passo (manual, após o merge)

### 2.1 Neon (banco)
1. Criar conta em https://neon.tech (Free, sem cartão) → New Project.
2. Copiar a **Connection string do pooler** (o host tem `-pooler` no
   nome; ela já vem com `sslmode=require`).
3. Guardar como `DATABASE_URL` (vai para a Vercel no passo 2.3).

### 2.2 Supabase (uploads)
1. Criar conta em https://supabase.com (Free, sem cartão) → New Project.
2. Storage → Create bucket `uploads`, **privado**.
3. Settings → API: copiar `Project URL` (`SUPABASE_URL`) e a
   `service_role` key (`SUPABASE_SERVICE_ROLE_KEY` — é segredo, nunca
   vai para o front).
4. O bucket pode ser outro nome — aí ajuste `SUPABASE_STORAGE_BUCKET`.

### 2.3 Vercel — projeto NOVO para a API
O front já tem o projeto dele (`sistema-de-gest-o-de-processos-bi2g`).
A API precisa de um projeto separado no mesmo repo:

1. Vercel → Add New → Project → importar
   `MichelAlmeida1990/Sistema-de-gest-o-de-processos`.
2. **Root Directory: repositório raiz** (o padrão). Framework: Other.
   Build Command: vazio (a Vercel instala `requirements.txt` da raiz,
   que aponta para `backend/requirements-deploy.txt`).
3. Environment Variables (Production):
   - `ENVIRONMENT=production`
   - `DATABASE_URL` — a do Neon (pooler)
   - `SECRET_KEY` — gerar com `openssl rand -hex 32`
   - `DATAJUD_API_KEY` — a nova, gerada no portal do CNJ (revogar a
     antiga primeiro — PR #1)
   - `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`,
     `SUPABASE_STORAGE_BUCKET=uploads`
   - `CRON_SECRET` — gerar com `openssl rand -hex 32`
   - `ALLOWED_HOSTS` — o domínio do front (ou `*` por enquanto)
   - SMTP (`SMTP_HOST`, `SMTP_USER`, `SMTP_PASSWORD`) quando houver
4. Deploy. Anotar a URL, ex.:
   `https://gestao-processos-api.vercel.app`.

### 2.4 Banco — primeira migração
```bash
cd backend
DATABASE_URL="<url-do-pooler>" alembic upgrade head
# Cria as tabelas no Neon. Depois, criar o primeiro admin:
ADMIN_EMAIL="<email>" ADMIN_PASSWORD="<senha-forte>" python create_admin.py
```
As tabelas do funil não estão na baseline (o modelo não é importado
em `app.models`): rodar `python create_funnel_tables.py` com a mesma
`DATABASE_URL`, como já era feito antes.

### 2.5 Vercel — projeto do FRONT
No projeto `sistema-de-gest-o-de-processos-bi2g`, definir:
- `VITE_API_URL=https://gestao-processos-api.vercel.app/api/v1`
- `VITE_ENABLE_WEBSOCKET=false`
- Redeploy do front.

### 2.6 Smoke test
1. Login no front → deve listar processos (nada de `localhost`).
2. Criar um processo → salvar → recarregar (o dado persiste no Neon).
3. Upload de um PDF num processo → download abre o arquivo (via URL
   assinada do Supabase).
4. DataJud: buscar um processo por nº CNJ (com a chave nova).
5. `GET https://<api>/api/v1/status` → `{"status": "active"}`.
6. `POST https://<api>/api/v1/deadlines/check` sem segredo → 401;
   com segredo → 501 (esperado até o P0-05).
7. Medir o cold start (primeira request após idle) e o tempo das
   rotas pesadas (PDF/diagnóstico) contra o teto da função (300 s).

## 3. Limites que importam (dez/2026)

- Vercel Hobby: 1M invocações/mês, pacote Python 500 MB, cron 1×/dia.
  Ao estourar, pausa (não cobra).
- Neon Free: 1 GB/projeto, 100 CU-h/mês, escala a zero após 5 min
  sem uso; dados nunca apagados.
- Supabase Storage Free: 1 GB, upload máx. 50 MB (o app já limita
  a 50 MB).
- Backup: nenhum free tier inclui backup automático. Desde o dia 1,
  agendar `pg_dump` (GitHub Actions) para um bucket — fora deste PR.

## 4. Fallback

Se a Vercel recusar o pacote Python ou o limite de 500 MB morder:
Render web service Free (Python nativo, sem Docker — `render.yaml` /
`Procfile` já existem no repo) + Neon + Supabase Storage. Perdas:
a API dorme após 15 min (~60 s para acordar) e não há cron grátis
no Render — o job de prazos passa a ser disparado pelo Vercel Cron
(chamando o endpoint no Render) ou por GitHub Actions agendado.

## 5. O que este PR NÃO faz

- Não faz merge, não faz deploy, não cria contas (Neon/Supabase/
  Vercel) — tudo isso é manual e está na seção 2.
- Não implementa o ciclo de prazos (P0-05): o endpoint de cron é
  um stub que responde 501 até lá.
- Não reescreve o histórico do git (`.history/` com segredos
  continua no histórico — é outro P0).
- Não remove os 4 mocks de notificação do `notificationStore` (dado
  fabricado pré-existente); o polling apenas adiciona as reais.
- Não mexe no `SECRET_KEY` (isso é o PR #1) nem em nenhum outro P0.
