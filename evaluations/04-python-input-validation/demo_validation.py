"""
Demo executavel: prova que original.py lanca excecoes nao tratadas
(potencial erro 500 / DoS) para entradas malformadas comuns, e que
fixed.py trata todas graciosamente retornando False.

Rodar com: python3 demo_validation.py
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

import original
import fixed

# Casos que uma API real recebe o tempo todo: campos ausentes, tipos
# errados (ex.: idade vinda como string de um form), payloads
# malformados. Nenhum desses deveria derrubar o processo.
malformed_cases = [
    ("email ausente", {"age": 25}),
    ("age ausente", {"email": "a@b.com"}),
    ("age como string", {"email": "a@b.com", "age": "25"}),
    ("email None explicito", {"email": None, "age": 25}),
    ("data nao e um dict", "isso nao e um dict"),
]

valid_cases = [
    ("cadastro valido simples", {"email": "ana@example.com", "age": 30}),
    ("cadastro valido com website", {"email": "ana@example.com", "age": 30, "website": "https://ana.dev"}),
]

invalid_but_should_not_crash = [
    ("email sem @", {"email": "nao-e-email", "age": 30}),
    ("age negativa", {"email": "a@b.com", "age": -5}),
    ("age > 150", {"email": "a@b.com", "age": 999}),
]


def try_call(fn, data):
    try:
        return fn(data), None
    except Exception as e:
        return None, f"{type(e).__name__}: {e}"


print("=== Casos malformados (campos ausentes / tipo errado) ===")
original_crashed = 0
fixed_crashed = 0
for label, data in malformed_cases:
    o_result, o_err = try_call(original.validate_user_input, data)
    f_result, f_err = try_call(fixed.validate_user_input, data)
    print(f"  [{label}]")
    print(f"    original -> {'CRASH: ' + o_err if o_err else o_result}")
    print(f"    fixed    -> {'CRASH: ' + f_err if f_err else f_result}")
    if o_err:
        original_crashed += 1
    if f_err:
        fixed_crashed += 1

print()
print("=== Casos validos (devem retornar True nos dois) ===")
both_valid_ok = True
for label, data in valid_cases:
    o_result, _ = try_call(original.validate_user_input, data)
    f_result, _ = try_call(fixed.validate_user_input, data)
    print(f"  [{label}] original={o_result}  fixed={f_result}")
    if not (o_result is True and f_result is True):
        both_valid_ok = False

print()
print("=== Casos invalidos SEM tipo errado (devem retornar False, sem crash) ===")
both_invalid_ok = True
for label, data in invalid_but_should_not_crash:
    o_result, o_err = try_call(original.validate_user_input, data)
    f_result, f_err = try_call(fixed.validate_user_input, data)
    print(f"  [{label}] original={o_result}{' (CRASH)' if o_err else ''}  fixed={f_result}{' (CRASH)' if f_err else ''}")
    if f_result is not False or f_err:
        both_invalid_ok = False

print()
print(f"[original] crashou em {original_crashed}/{len(malformed_cases)} casos malformados (esperado: > 0, ou seja, TEM bug)")
print(f"[fixed]    crashou em {fixed_crashed}/{len(malformed_cases)} casos malformados (esperado: 0)")

assert original_crashed > 0, "esperado: original deveria crashar em pelo menos um caso malformado"
assert fixed_crashed == 0, "esperado: fixed nunca deveria crashar"
assert both_valid_ok, "esperado: ambos aceitam os casos validos"
assert both_invalid_ok, "esperado: fixed rejeita (False) os casos invalidos sem crashar"
print()
print("Resultado confirmado: original crasha com entrada malformada; fixed trata tudo graciosamente. OK")
