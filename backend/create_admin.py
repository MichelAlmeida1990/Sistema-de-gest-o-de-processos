#!/usr/bin/env python3
"""
Criar (ou atualizar) o primeiro usuário administrador.

Uso (fora da aplicação — não há seed automático de usuários):
    ADMIN_EMAIL=voce@escritorio.com ADMIN_PASSWORD='senha-forte' python backend/create_admin.py

As credenciais vêm SOMENTE das variáveis de ambiente ADMIN_EMAIL e
ADMIN_PASSWORD — não há defaults nem senhas fixas no código. A senha
precisa ter ao menos 8 caracteres. Requer SECRET_KEY definida no
ambiente (a aplicação falha na inicialização sem ela).
"""

import os
import sys

# Permitir rodar a partir da raiz do repo ou de backend/
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def create_admin_user():
    """Criar ou atualizar o usuário administrador a partir de env vars."""
    admin_email = os.environ.get("ADMIN_EMAIL")
    admin_password = os.environ.get("ADMIN_PASSWORD")

    if not admin_email or not admin_password:
        print("❌ Defina ADMIN_EMAIL e ADMIN_PASSWORD no ambiente.")
        print("   Exemplo:")
        print("   ADMIN_EMAIL=voce@escritorio.com ADMIN_PASSWORD='senha-forte' "
              "python backend/create_admin.py")
        sys.exit(1)

    if len(admin_password) < 8:
        print("❌ ADMIN_PASSWORD precisa ter ao menos 8 caracteres.")
        sys.exit(1)

    from app.core.database import get_db
    from app.models.user import User, UserRole
    from app.services.auth import AuthService

    db = next(get_db())

    existing_user = db.query(User).filter(User.email == admin_email).first()
    if existing_user:
        print("Usuário já existe. Atualizando senha e perfil...")
        existing_user.hashed_password = AuthService.get_password_hash(admin_password)
        existing_user.is_active = True
        existing_user.is_verified = True
        existing_user.role = UserRole.ADMIN
        db.commit()
        print(f"✅ Senha do administrador {admin_email} atualizada!")
    else:
        print("Criando novo usuário administrador...")
        admin_user = User(
            email=admin_email,
            username=admin_email.split("@")[0],
            full_name="Administrador",
            hashed_password=AuthService.get_password_hash(admin_password),
            is_active=True,
            is_verified=True,
            role=UserRole.ADMIN,
            status="ACTIVE",
        )
        db.add(admin_user)
        db.commit()
        print(f"✅ Usuário administrador {admin_email} criado com sucesso!")

    db.close()


if __name__ == "__main__":
    create_admin_user()
