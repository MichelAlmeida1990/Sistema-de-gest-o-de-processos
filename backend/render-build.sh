#!/bin/bash

# Render Build Script para FastAPI
echo "🚀 Iniciando build do backend..."

# Instalar dependências
echo "📦 Instalando dependências..."
pip install -r requirements.txt

# Executar migrações do banco
echo "🗄️ Executando migrações..."
python init_db.py

# NÃO há mais seed automático no build: nem usuário admin
# (create_admin.py exige ADMIN_EMAIL/ADMIN_PASSWORD e é manual)
# nem dados de exemplo (seed_data.py foi removido — semeava usuários
# com a senha fraca 123456). O primeiro admin é criado fora da
# aplicação, após o deploy, com as variáveis de ambiente.

echo "✅ Build concluído com sucesso!"
