# ===========================================
# CONFIGURAÇÕES DA APLICAÇÃO
# ===========================================

from typing import List, Optional
from pydantic import BaseModel, validator
import os


class Settings(BaseModel):
    """Configurações da aplicação usando Pydantic."""

    # ===========================================
    # INFORMAÇÕES BÁSICAS
    # ===========================================
    PROJECT_NAME: str = "Sistema de Gestão de Processos"
    VERSION: str = "1.0.0"
    DESCRIPTION: str = (
        "Sistema web para controle de processos e gestão de cálculos"
    )
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    # ===========================================
    # API
    # ===========================================
    API_V1_STR: str = "/api/v1"
    ALLOWED_HOSTS: List[str] = ["*"]

    # ===========================================
    # BANCO DE DADOS
    # ===========================================
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "gestao_processos"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres123"

    # URL do banco (Render fornece via DATABASE_URL)
    DATABASE_URL: Optional[str] = None

    @property
    def database_url(self) -> str:
        """URL de conexão com o banco."""
        if self.DATABASE_URL:
            return self.DATABASE_URL
        # Em produção NÃO há fallback: subir sem banco é pior do que
        # falhar no boot com erro claro (o fallback silencioso para
        # SQLite já causou perda de dados — a auditoria P0-15).
        if self.ENVIRONMENT == "production":
            raise RuntimeError(
                "DATABASE_URL não definida em produção. Configure a "
                "variável de ambiente com a URL do Neon (pooler) antes "
                "do deploy. Ver docs/DEPLOY_GRATUITO.md."
            )
        # Desenvolvimento local: SQLite se PostgreSQL não estiver disponível
        if self.ENVIRONMENT == "development":
            # Tentar SQLite primeiro para desenvolvimento local
            return "sqlite:///./app_data.db"
        return (
            f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    # ===========================================
    # REDIS
    # ===========================================
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: Optional[str] = None
    REDIS_DB: int = 0

    @property
    def REDIS_URL(self) -> str:
        """URL de conexão com o Redis."""
        if self.REDIS_PASSWORD:
            return (
                f"redis://:{self.REDIS_PASSWORD}@"
                f"{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
            )
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

    # ===========================================
    # SEGURANÇA
    # ===========================================
    SECRET_KEY: str = "your-super-secret-key-change-in-production-123456789"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    ALGORITHM: str = "HS256"

    # Criptografia
    ENCRYPTION_KEY: str = "your-encryption-key-32-characters"

    # 2FA
    TOTP_ISSUER: str = "Gestão Processos"

    # ===========================================
    # API EXTERNA - DATAJUD
    # ===========================================
    DATAJUD_BASE_URL: str = (
        "https://api-publica.datajud.cnj.jus.br"
    )
    # Sem default: a chave do CNJ é segredo e só existe em variável de
    # ambiente. O valor antigo estava hardcoded no repo (auditoria) e
    # precisa ser revogado no portal do CNJ (ver PR #1).
    DATAJUD_API_KEY: Optional[str] = None
    DATAJUD_TIMEOUT: int = 30
    DATAJUD_RATE_LIMIT_PER_MINUTE: int = 60
    DATAJUD_ENABLED: bool = True

    # ===========================================
    # UPLOAD DE ARQUIVOS
    # ===========================================
    UPLOAD_DIR: str = "./uploads"
    MAX_FILE_SIZE: int = 52428800  # 50MB
    ALLOWED_FILE_TYPES: List[str] = [
        "application/pdf",
        "image/jpeg",
        "image/png"
    ]

    # ===========================================
    # SUPABASE STORAGE (uploads em produção serverless)
    # ===========================================
    # Sem estes valores o app usa disco local (desenvolvimento).
    # Em produção, configurar na Vercel; ver docs/DEPLOY_GRATUITO.md.
    SUPABASE_URL: Optional[str] = None
    SUPABASE_SERVICE_ROLE_KEY: Optional[str] = None
    SUPABASE_STORAGE_BUCKET: str = "uploads"

    # ===========================================
    # CRON (Vercel Cron — job diário de prazos)
    # ===========================================
    # Segredo enviado pela Vercel no header Authorization das
    # chamadas do cron. Sem ele, POST /api/v1/deadlines/check
    # responde 503. Gerar com: openssl rand -hex 32
    CRON_SECRET: Optional[str] = None

    # ===========================================
    # EMAIL
    # ===========================================
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    FROM_EMAIL: str = "noreply@gestaoprocessos.com"
    FROM_NAME: str = "Sistema Gestão Processos"

    # ===========================================
    # LOGGING
    # ===========================================
    LOG_LEVEL: str = "INFO"
    LOG_DIR: str = "./logs"
    SENTRY_DSN: Optional[str] = None

    # ===========================================
    # RATE LIMITING
    # ===========================================
    RATE_LIMIT_PER_MINUTE: int = 60
    RATE_LIMIT_PER_HOUR: int = 1000

    # ===========================================
    # BACKUP
    # ===========================================
    BACKUP_DIR: str = "./backups"
    BACKUP_CRON: str = "0 2 * * *"  # Diário às 2h
    BACKUP_RETENTION_DAYS: int = 30

    # ===========================================
    # CONFIGURAÇÕES DE NEGÓCIO
    # ===========================================
    DEFAULT_CURRENCY: str = "BRL"
    TIMEZONE: str = "America/Sao_Paulo"
    DATE_FORMAT: str = "%d/%m/%Y"
    DATETIME_FORMAT: str = "%d/%m/%Y %H:%M:%S"

    # ===========================================
    # IA - HUGGING FACE
    # ===========================================
    HUGGINGFACE_API_TOKEN: Optional[str] = ""
    HUGGINGFACE_MODE: str = "api"  # "api" ou "local"
    HUGGINGFACE_MODEL: str = "distilbert-base-uncased"
    HUGGINGFACE_LLM_MODEL: str = "gpt2"  # Modelo mais confiável e sempre disponível
    AI_REQUEST_TIMEOUT: int = 60
    AI_CACHE_ENABLED: bool = True

    # ===========================================
    # VALIDAÇÕES
    # ===========================================

    @validator("SECRET_KEY")
    @classmethod
    def validate_secret_key(cls, v):
        """Validar se a chave secreta é segura."""
        if len(v) < 32:
            raise ValueError(
                "SECRET_KEY deve ter pelo menos 32 caracteres"
            )
        return v

    # @validator("ENCRYPTION_KEY")
    # def validate_encryption_key(cls, v):
    #     """Validar se a chave de criptografia é válida."""
    #     if len(v) != 32:
    #         raise ValueError(
    #             "ENCRYPTION_KEY deve ter exatamente 32 caracteres"
    #         )
    #     return v

    @validator("ALLOWED_HOSTS")
    @classmethod
    def validate_allowed_hosts(cls, v):
        """Validar hosts permitidos."""
        if "*" in v and len(v) > 1:
            raise ValueError("Não é possível usar '*' com outros hosts")
        return v

    class Config:
        """Configurações do Pydantic."""
        case_sensitive = True

    @classmethod
    def load_from_env(cls):
        """Carregar configurações das variáveis de ambiente."""
        return cls(
            # Informações básicas
            PROJECT_NAME=os.getenv(
                "PROJECT_NAME", "Sistema de Gestão de Processos"
            ),
            VERSION=os.getenv("VERSION", "1.0.0"),
            DESCRIPTION=os.getenv(
                "DESCRIPTION",
                "Sistema web para controle de processos e gestão de cálculos"
            ),
            ENVIRONMENT=os.getenv("ENVIRONMENT", "development"),
            DEBUG=os.getenv("DEBUG", "true").lower() == "true",

            # API
            API_V1_STR=os.getenv("API_V1_STR", "/api/v1"),
            ALLOWED_HOSTS=os.getenv("ALLOWED_HOSTS", "*").split(","),

            # Banco de dados
            POSTGRES_HOST=os.getenv("POSTGRES_HOST", "localhost"),
            POSTGRES_PORT=int(os.getenv("POSTGRES_PORT", "5432")),
            POSTGRES_DB=os.getenv("POSTGRES_DB", "gestao_processos"),
            POSTGRES_USER=os.getenv("POSTGRES_USER", "postgres"),
            POSTGRES_PASSWORD=os.getenv(
                "POSTGRES_PASSWORD", "postgres123"
            ),
            DATABASE_URL=os.getenv("DATABASE_URL"),

            # Redis
            REDIS_HOST=os.getenv("REDIS_HOST", "localhost"),
            REDIS_PORT=int(os.getenv("REDIS_PORT", "6379")),
            REDIS_PASSWORD=os.getenv("REDIS_PASSWORD"),
            REDIS_DB=int(os.getenv("REDIS_DB", "0")),

            # Segurança
            SECRET_KEY=os.getenv(
                "SECRET_KEY",
                "your-super-secret-key-change-in-production-123456789"
            ),
            ACCESS_TOKEN_EXPIRE_MINUTES=int(
                os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
            ),
            REFRESH_TOKEN_EXPIRE_DAYS=int(
                os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7")
            ),
            ALGORITHM=os.getenv("ALGORITHM", "HS256"),
            ENCRYPTION_KEY=os.getenv(
                "ENCRYPTION_KEY", "your-encryption-key-32-characters"
            ),
            TOTP_ISSUER=os.getenv("TOTP_ISSUER", "Gestão Processos"),

            # Upload de arquivos
            UPLOAD_DIR=os.getenv("UPLOAD_DIR", "./uploads"),
            MAX_FILE_SIZE=int(os.getenv("MAX_FILE_SIZE", "52428800")),
            ALLOWED_FILE_TYPES=os.getenv(
                "ALLOWED_FILE_TYPES",
                "application/pdf,image/jpeg,image/png"
            ).split(","),

            # Supabase Storage (uploads em produção serverless)
            SUPABASE_URL=os.getenv("SUPABASE_URL"),
            SUPABASE_SERVICE_ROLE_KEY=os.getenv(
                "SUPABASE_SERVICE_ROLE_KEY"
            ),
            SUPABASE_STORAGE_BUCKET=os.getenv(
                "SUPABASE_STORAGE_BUCKET", "uploads"
            ),

            # Cron (Vercel Cron — job diário de prazos)
            CRON_SECRET=os.getenv("CRON_SECRET"),

            # Email
            SMTP_HOST=os.getenv("SMTP_HOST"),
            SMTP_PORT=int(os.getenv("SMTP_PORT", "587")),
            SMTP_USER=os.getenv("SMTP_USER"),
            SMTP_PASSWORD=os.getenv("SMTP_PASSWORD"),
            FROM_EMAIL=os.getenv(
                "FROM_EMAIL", "noreply@gestaoprocessos.com"
            ),
            FROM_NAME=os.getenv(
                "FROM_NAME", "Sistema Gestão Processos"
            ),

            # Logging
            LOG_LEVEL=os.getenv("LOG_LEVEL", "INFO"),
            LOG_DIR=os.getenv("LOG_DIR", "./logs"),
            SENTRY_DSN=os.getenv("SENTRY_DSN"),

            # Rate limiting
            RATE_LIMIT_PER_MINUTE=int(
                os.getenv("RATE_LIMIT_PER_MINUTE", "60")
            ),
            RATE_LIMIT_PER_HOUR=int(
                os.getenv("RATE_LIMIT_PER_HOUR", "1000")
            ),

            # Backup
            BACKUP_DIR=os.getenv("BACKUP_DIR", "./backups"),
            BACKUP_CRON=os.getenv("BACKUP_CRON", "0 2 * * *"),
            BACKUP_RETENTION_DAYS=int(
                os.getenv("BACKUP_RETENTION_DAYS", "30")
            ),

            # Configurações de negócio
            DEFAULT_CURRENCY=os.getenv("DEFAULT_CURRENCY", "BRL"),
            TIMEZONE=os.getenv("TIMEZONE", "America/Sao_Paulo"),
            DATE_FORMAT=os.getenv("DATE_FORMAT", "%d/%m/%Y"),
            DATETIME_FORMAT=os.getenv(
                "DATETIME_FORMAT", "%d/%m/%Y %H:%M:%S"
            ),

            # API DataJud (CNJ)
            DATAJUD_BASE_URL=os.getenv(
                "DATAJUD_BASE_URL",
                "https://api-publica.datajud.cnj.jus.br"
            ),
            # DataJud (CNJ) — chave só via variável de ambiente, sem
            # default no código (o valor antigo estava hardcoded no
            # repo e precisa ser revogado no portal do CNJ).
            DATAJUD_API_KEY=os.getenv("DATAJUD_API_KEY"),
            DATAJUD_TIMEOUT=int(os.getenv("DATAJUD_TIMEOUT", "30")),
            DATAJUD_RATE_LIMIT_PER_MINUTE=int(
                os.getenv("DATAJUD_RATE_LIMIT_PER_MINUTE", "60")
            ),
            DATAJUD_ENABLED=os.getenv(
                "DATAJUD_ENABLED", "true"
            ).lower() == "true",

            # API RD Station
            RDSTATION_API_TOKEN=os.getenv("RDSTATION_API_TOKEN", ""),
            RDSTATION_PUBLIC_TOKEN=os.getenv("RDSTATION_PUBLIC_TOKEN", ""),
            RDSTATION_ENABLED=os.getenv(
                "RDSTATION_ENABLED", "false"
            ).lower() == "true",

            # IA - Hugging Face
            HUGGINGFACE_API_TOKEN=os.getenv("HUGGINGFACE_API_TOKEN", ""),
            HUGGINGFACE_MODE=os.getenv("HUGGINGFACE_MODE", "api"),
            HUGGINGFACE_MODEL=os.getenv(
                "HUGGINGFACE_MODEL", "distilbert-base-uncased"
            ),
            HUGGINGFACE_LLM_MODEL=os.getenv(
                "HUGGINGFACE_LLM_MODEL", "gpt2"
            ),
            AI_REQUEST_TIMEOUT=int(os.getenv("AI_REQUEST_TIMEOUT", "60")),
            AI_CACHE_ENABLED=os.getenv(
                "AI_CACHE_ENABLED", "true"
            ).lower() == "true",
        )


# Instância global das configurações
settings = Settings.load_from_env()

# ===========================================
# CONFIGURAÇÕES POR AMBIENTE
# ===========================================


def get_database_url() -> str:
    """Obter URL do banco baseada no ambiente."""
    # Sempre usar variável de ambiente se disponível
    env_url = os.getenv("DATABASE_URL")
    if env_url:
        return env_url
    return settings.database_url


def get_redis_url() -> str:
    """Obter URL do Redis baseada no ambiente."""
    # Sempre usar variável de ambiente se disponível
    env_url = os.getenv("REDIS_URL")
    if env_url:
        return env_url
    return settings.REDIS_URL


def is_development() -> bool:
    """Verificar se está em ambiente de desenvolvimento."""
    return settings.ENVIRONMENT == "development"


def is_production() -> bool:
    """Verificar se está em ambiente de produção."""
    return settings.ENVIRONMENT == "production"
