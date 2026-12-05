# ===========================================
# TESTES DE SEGURANÇA DA AUTENTICAÇÃO (P0-01)
# ===========================================
#
# Cobre o fix do login sem validação de senha, do registro aberto como
# admin, da auto-promoção via PUT /users/me e do SECRET_KEY padrão.
# Banco SQLite em memória; SECRET_KEY de teste vem de conftest.py.

import os
import subprocess
import sys

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.core.database import get_db
from app.models.base import Base
from app.models.user import User, UserRole
from app.services.auth import AuthService

SQLALCHEMY_DATABASE_URL = "sqlite://"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture
def client():
    Base.metadata.create_all(bind=engine)
    with TestClient(app, raise_server_exceptions=False) as c:
        yield c
    Base.metadata.drop_all(bind=engine)


def _register(client, email="cliente@teste.com", password="TestPass123", **extra):
    body = {
        "email": email,
        "username": email.split("@")[0],
        "full_name": "Usuário Teste",
        "password": password,
    }
    body.update(extra)
    return client.post("/api/v1/auth/register", json=body)


def _login(client, email, password):
    return client.post(
        "/api/v1/auth/login", json={"email": email, "password": password}
    )


def _make_admin():
    """Criar um admin direto no banco de teste (como faria create_admin.py)."""
    db = TestingSessionLocal()
    admin = User(
        email="admin@teste.com",
        username="admin",
        full_name="Administrador Teste",
        hashed_password=AuthService.get_password_hash("AdminPass123"),
        is_active=True,
        is_verified=True,
        role=UserRole.ADMIN,
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    db.close()
    return admin


def test_login_wrong_password_rejected(client):
    """Senha errada não gera token (antes, qualquer senha logava)."""
    assert _register(client).status_code in (200, 201)
    response = _login(client, "cliente@teste.com", "SenhaErrada123")
    assert response.status_code == 401
    assert response.json()["detail"] == "Email ou senha incorretos"


def test_login_correct_password_works(client):
    """Senha certa continua logando e devolve token + perfil."""
    assert _register(client).status_code in (200, 201)
    response = _login(client, "cliente@teste.com", "TestPass123")
    assert response.status_code == 200
    data = response.json()
    assert data["token"]["access_token"]
    assert data["user"]["email"] == "cliente@teste.com"
    assert data["user"]["role"] == "client"


def test_login_unknown_email_same_generic_error(client):
    """E-mail inexistente dá o MESMO erro genérico (sem enumeração)."""
    response = _login(client, "nao-existe@teste.com", "QualquerSenha123")
    assert response.status_code == 401
    assert response.json()["detail"] == "Email ou senha incorretos"


def test_register_forces_client_role(client):
    """Registro com role=admin no corpo ainda cria CLIENT."""
    response = _register(client, role="admin")
    assert response.status_code in (200, 201)
    login = _login(client, "cliente@teste.com", "TestPass123")
    assert login.status_code == 200
    assert login.json()["user"]["role"] == "client"


def test_update_me_cannot_promote_to_admin(client):
    """PUT /users/me com role=admin não muda o perfil."""
    assert _register(client).status_code in (200, 201)
    login = _login(client, "cliente@teste.com", "TestPass123")
    token = login.json()["token"]["access_token"]
    response = client.put(
        "/api/v1/users/me",
        json={"role": "admin"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert response.json()["role"] == "client"


def test_admin_can_create_user_with_role(client):
    """Admin continua podendo criar usuário com perfil (POST /users/)."""
    _make_admin()
    login = _login(client, "admin@teste.com", "AdminPass123")
    assert login.status_code == 200
    token = login.json()["token"]["access_token"]
    response = client.post(
        "/api/v1/users/",
        json={
            "email": "advogado@teste.com",
            "username": "advogado",
            "full_name": "Advogado Teste",
            "password": "TestPass123",
            "role": "lawyer",
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 201
    assert response.json()["role"] == "lawyer"


def _run_config_without_secret_key():
    """Roda load_from_env() num processo limpo, sem SECRET_KEY."""
    env = {k: v for k, v in os.environ.items() if k != "SECRET_KEY"}
    backend_dir = os.path.join(os.path.dirname(__file__), "..")
    return subprocess.run(
        [
            sys.executable,
            "-c",
            "from app.core.config import Settings; Settings.load_from_env()",
        ],
        env=env,
        cwd=backend_dir,
        capture_output=True,
        text=True,
        timeout=60,
    )


def test_missing_secret_key_fails_boot():
    """Sem SECRET_KEY o boot falha (fail fast, sem default)."""
    result = _run_config_without_secret_key()
    assert result.returncode != 0
    assert "SECRET_KEY" in (result.stderr + result.stdout)


def test_compromised_default_secret_key_rejected():
    """O valor padrão antigo (publicado no repo) é rejeitado."""
    env = dict(os.environ)
    env["SECRET_KEY"] = "your-super-secret-key-change-in-production-123456789"
    backend_dir = os.path.join(os.path.dirname(__file__), "..")
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "from app.core.config import Settings; Settings.load_from_env()",
        ],
        env=env,
        cwd=backend_dir,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode != 0
    assert "comprometido" in (result.stderr + result.stdout)
