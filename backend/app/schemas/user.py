# ===========================================
# SCHEMAS DE USUÁRIO
# ===========================================

from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field, validator
from datetime import datetime
from enum import Enum

from app.models.user import UserRole, UserStatus

class UserCreate(BaseModel):
    """Schema para criação de usuário (registro público).

    Não contém `role`: o registro público sempre cria um CLIENTE
    (ver `POST /auth/register`). A criação com perfil específico é
    exclusiva de administradores via `UserCreateAdmin`.
    """
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=100)
    full_name: str = Field(..., min_length=2, max_length=255)
    password: str = Field(..., min_length=8)
    phone: Optional[str] = Field(None, max_length=20)

    @validator('password')
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('Senha deve ter pelo menos 8 caracteres')
        if not any(c.isupper() for c in v):
            raise ValueError('Senha deve conter pelo menos uma letra maiúscula')
        if not any(c.islower() for c in v):
            raise ValueError('Senha deve conter pelo menos uma letra minúscula')
        if not any(c.isdigit() for c in v):
            raise ValueError('Senha deve conter pelo menos um número')
        return v


class UserCreateAdmin(UserCreate):
    """Schema para criação de usuário por um administrador.

    Usado apenas pelo endpoint admin `POST /users/`. Ao contrário do
    registro público, aqui o perfil (`role`) pode ser escolhido.
    """
    role: UserRole = UserRole.LAWYER

class UserUpdate(BaseModel):
    """Schema para atualização de usuário (apenas admin)."""
    email: Optional[EmailStr] = None
    username: Optional[str] = Field(None, min_length=3, max_length=100)
    full_name: Optional[str] = Field(None, min_length=2, max_length=255)
    phone: Optional[str] = Field(None, max_length=20)
    role: Optional[UserRole] = None
    status: Optional[UserStatus] = None
    avatar_url: Optional[str] = None
    bio: Optional[str] = None
    timezone: Optional[str] = None
    language: Optional[str] = None


class UserUpdateSelf(BaseModel):
    """Schema para o usuário atualizar o próprio perfil (`PUT /users/me`).

    Deliberadamente NÃO contém `role`, `status` nem `is_active`: um
    usuário não pode se promover nem alterar o próprio status.
    A troca de e-mail/username continua bloqueada no endpoint.
    """
    email: Optional[EmailStr] = None
    username: Optional[str] = Field(None, min_length=3, max_length=100)
    full_name: Optional[str] = Field(None, min_length=2, max_length=255)
    phone: Optional[str] = Field(None, max_length=20)
    avatar_url: Optional[str] = None
    bio: Optional[str] = None
    timezone: Optional[str] = None
    language: Optional[str] = None

class UserLogin(BaseModel):
    """Schema para login de usuário."""
    email: EmailStr
    password: str
    totp_code: Optional[str] = None

class UserProfile(BaseModel):
    """Schema para perfil de usuário."""
    id: int
    email: str
    username: str
    full_name: str
    phone: Optional[str]
    role: UserRole
    status: UserStatus
    is_active: bool
    is_verified: bool
    is_2fa_enabled: bool
    avatar_url: Optional[str]
    bio: Optional[str]
    timezone: str
    language: str
    last_login: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        # Necessário para usar UserProfile.from_orm(user) em ambientes com Pydantic 1.x
        orm_mode = True
        from_attributes = True

class UserResponse(BaseModel):
    """Schema para resposta de usuário."""
    id: int
    email: str
    username: str
    full_name: str
    phone: Optional[str]
    role: UserRole
    status: UserStatus
    is_active: bool
    is_verified: bool
    is_2fa_enabled: bool
    avatar_url: Optional[str]
    bio: Optional[str]
    timezone: str
    language: str
    last_login: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True
        from_attributes = True

class UserChangePassword(BaseModel):
    """Schema para mudança de senha."""
    current_password: str
    new_password: str = Field(..., min_length=8)
    
    @validator('new_password')
    def validate_new_password(cls, v):
        if len(v) < 8:
            raise ValueError('Nova senha deve ter pelo menos 8 caracteres')
        if not any(c.isupper() for c in v):
            raise ValueError('Nova senha deve conter pelo menos uma letra maiúscula')
        if not any(c.islower() for c in v):
            raise ValueError('Nova senha deve conter pelo menos uma letra minúscula')
        if not any(c.isdigit() for c in v):
            raise ValueError('Nova senha deve conter pelo menos um número')
        return v

class UserList(BaseModel):
    """Schema para lista de usuários."""
    users: List[UserResponse]
    total: int
    page: int
    per_page: int

class UserSearch(BaseModel):
    """Schema para busca de usuários."""
    query: str = Field(..., min_length=1, max_length=100)
