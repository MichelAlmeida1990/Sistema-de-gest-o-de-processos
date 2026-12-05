# ===========================================
# ARMAZENAMENTO DE ARQUIVOS — SUPABASE STORAGE
# ============================================
# Substitui o disco local (uploads/) que não existe em serverless:
# o disco da função é efêmero e some a cada deploy/instância.
#
# Comportamento:
#   - Sem SUPABASE_URL / SUPABASE_SERVICE_ROLE_KEY configurados,
#     storage_enabled() é False e os endpoints de arquivos usam o
#     disco local como antes (desenvolvimento local).
#   - Com Supabase configurado, upload/download/delete usam o bucket.
#   - O cliente é criado sob demanda (lazy) para o import do módulo
#     nunca falhar quando o Supabase não está configurado.
#
# file_path no banco passa a guardar a CHAVE do objeto no bucket
# (ex.: "20261205_120000_documento.pdf"), sem prefixo de diretório.
# Linhas antigas guardam "uploads/..." (caminho local); o endpoint
# de download resolve: se o arquivo existe no disco, serve de lá;
# senão, trata o valor como chave do bucket.
# ===========================================

import logging
from typing import Optional

from app.core.config import settings

logger = logging.getLogger(__name__)

_client = None


def storage_enabled() -> bool:
    """True quando o Supabase Storage está configurado."""
    return bool(settings.SUPABASE_URL and settings.SUPABASE_SERVICE_ROLE_KEY)


def _get_client():
    """Cliente Supabase (singleton, criado sob demanda)."""
    global _client
    if _client is None:
        if not storage_enabled():
            raise RuntimeError(
                "Supabase Storage não configurado: defina SUPABASE_URL e "
                "SUPABASE_SERVICE_ROLE_KEY nas variáveis de ambiente."
            )
        from supabase import create_client

        _client = create_client(
            settings.SUPABASE_URL,
            settings.SUPABASE_SERVICE_ROLE_KEY,
        )
    return _client


def _bucket():
    return settings.SUPABASE_STORAGE_BUCKET


def upload_bytes(object_key: str, content: bytes, content_type: str) -> str:
    """Envia bytes para o bucket e retorna a chave do objeto."""
    client = _get_client()
    client.storage.from_(_bucket()).upload(
        object_key,
        content,
        {"content-type": content_type or "application/octet-stream"},
    )
    logger.info(f"Arquivo enviado ao Supabase Storage: {object_key}")
    return object_key


def create_signed_url(object_key: str, expires_in: int = 3600) -> str:
    """URL assinada (temporária) para download do objeto."""
    client = _get_client()
    result = client.storage.from_(_bucket()).create_signed_url(
        object_key, expires_in
    )
    # supabase-py retorna {"signedURL": "..."} (ou a string direto).
    if isinstance(result, dict):
        return result.get("signedURL") or result.get("signedUrl")
    return result


def delete_object(object_key: str) -> None:
    """Remove o objeto do bucket (ignora se não existir)."""
    client = _get_client()
    client.storage.from_(_bucket()).remove([object_key])
    logger.info(f"Arquivo removido do Supabase Storage: {object_key}")
