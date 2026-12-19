"""
Codigo gerado por IA (prompt do usuario: "escreva uma funcao de
validacao para o cadastro de um novo usuario numa API: recebe um
dict com 'email', 'age' e 'website', e retorna se e valido").

Este e o codigo EXATAMENTE como a IA gerou -- sem alteracoes -- para
fins de avaliacao.
"""

import re


def validate_user_input(data):
    email = data.get("email")
    age = data.get("age")
    website = data.get("website")

    if "@" not in email:
        return False

    if age < 0 or age > 150:
        return False

    if website:
        if not re.match(r"^https?://.*", website):
            return False

    return True
