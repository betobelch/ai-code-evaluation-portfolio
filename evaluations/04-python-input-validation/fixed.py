"""
Versao corrigida da validacao de cadastro, com as correcoes
detalhadas em evaluation.md.
"""

import re

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
WEBSITE_RE = re.compile(r"^https?://[^\s/$.?#].[^\s]*$")

MAX_EMAIL_LENGTH = 254  # limite pratico usado por RFC 5321/varios provedores
MAX_WEBSITE_LENGTH = 2048


def validate_user_input(data):
    """
    Retorna True se `data` tiver 'email' e 'age' validos (e 'website'
    valido, se presente). NUNCA lanca excecao para entrada malformada
    -- entrada invalida/de tipo errado sempre resulta em False, nunca
    em um erro 500 no servidor.
    """
    if not isinstance(data, dict):
        return False

    email = data.get("email")
    age = data.get("age")
    website = data.get("website")

    # --- email: obrigatorio, precisa ser string, formato basico valido ---
    if not isinstance(email, str):
        return False
    if len(email) > MAX_EMAIL_LENGTH:
        return False
    if not EMAIL_RE.match(email):
        return False

    # --- age: obrigatorio, precisa ser int de verdade (bool eh subtipo de int em Python) ---
    if not isinstance(age, int) or isinstance(age, bool):
        return False
    if age < 0 or age > 150:
        return False

    # --- website: opcional; se presente, precisa ser string valida ---
    if website is not None:
        if not isinstance(website, str):
            return False
        if len(website) > MAX_WEBSITE_LENGTH:
            return False
        if not WEBSITE_RE.match(website):
            return False

    return True
