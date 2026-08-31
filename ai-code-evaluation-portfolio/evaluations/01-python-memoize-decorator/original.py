"""
Código gerado por IA (prompt do usuário: "escreva um decorator de
memoization em Python para acelerar funções puras com argumentos
simples").

Este é o código EXATAMENTE como a IA gerou — sem alterações — para
fins de avaliação.
"""

def memoize(func):
    cache = {}

    def wrapper(*args, **kwargs):
        key = str(args) + str(kwargs)
        if key not in cache:
            cache[key] = func(*args, **kwargs)
        return cache[key]

    return wrapper


@memoize
def get_user_permissions(user_id, roles=[]):
    print(f"Calculando permissões para user {user_id}...")
    permissions = set(roles)
    if user_id == 1:
        permissions.add("admin")
    return permissions


@memoize
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)
