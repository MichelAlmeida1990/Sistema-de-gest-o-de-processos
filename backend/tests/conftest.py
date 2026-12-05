# A aplicação exige SECRET_KEY válida no boot (fail fast, sem default).
# Os testes usam uma chave descartável, só de teste.
import os

os.environ.setdefault(
    "SECRET_KEY", "test-secret-key-0123456789abcdef0123456789abcdef"
)
