"""
Demo executavel: prova 3 problemas no decorator original e confirma
que a versao corrigida resolve todos.

Rodar com:  python3 tests_demo_memoize.py  (dentro desta pasta)
"""

import sys
import os
import threading
import time
import io
import contextlib

sys.path.insert(0, os.path.dirname(__file__))

import original
import improved


def capture_prints(fn, *args, **kwargs):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        result = fn(*args, **kwargs)
    return result, buf.getvalue()


# ---------------------------------------------------------------
# Teste 1: chamada posicional vs. nomeada equivalente
# ---------------------------------------------------------------
def test_equivalence(get_user_permissions_fn, label):
    # usamos uma tupla em vez de lista: o cache do "improved" exige args
    # hashaveis (limitacao documentada em evaluation.md); o "original"
    # aceita qualquer coisa pois so faz str() dos args.
    _, out1 = capture_prints(get_user_permissions_fn, 1, ("editor",))
    _, out2 = capture_prints(get_user_permissions_fn, 1, roles=("editor",))
    recomputed = "Calculando" in out2  # se cacheou de verdade, a 2a chamada nao imprime
    print(f"[{label}] chamada nomeada equivalente recomputa em vez de usar cache? {recomputed}")
    return recomputed


# ---------------------------------------------------------------
# Teste 2: race condition entre threads na mesma chave
# ---------------------------------------------------------------
def make_slow_fn(call_count, lock):
    def slow_fn(x):
        with lock:
            call_count["n"] += 1
        time.sleep(0.2)
        return x * 2
    return slow_fn


def test_race_original():
    call_count = {"n": 0}
    lock = threading.Lock()
    slow_fn = make_slow_fn(call_count, lock)
    memoized = original.memoize(slow_fn)  # original.memoize eh decorator direto

    threads = [threading.Thread(target=memoized, args=(42,)) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    print(f"[original] funcao executada {call_count['n']}x para 5 chamadas concorrentes com a MESMA chave (esperado: 1x)")
    return call_count["n"]


def test_race_improved():
    call_count = {"n": 0}
    lock = threading.Lock()
    slow_fn = make_slow_fn(call_count, lock)
    memoized = improved.memoize()(slow_fn)  # improved.memoize eh uma factory

    threads = [threading.Thread(target=memoized, args=(42,)) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    print(f"[improved] funcao executada {call_count['n']}x para 5 chamadas concorrentes com a MESMA chave (esperado: 1x)")
    return call_count["n"]


# ---------------------------------------------------------------
# Teste 3: crescimento ilimitado do cache
# ---------------------------------------------------------------
def test_growth_original(n_calls=2000):
    def flat_call(n):
        return n * n
    memoized = original.memoize(flat_call)
    for i in range(n_calls):
        memoized(i)
    # original nao expoe cache_info -- inspeciona a closure manualmente
    size = memoized.__closure__[0].cell_contents.__len__() if memoized.__closure__ else None
    print(f"[original] apos {n_calls} chamadas com chaves distintas, tamanho do cache = {size} (sem limite configurado)")
    return size


def test_growth_improved(n_calls=2000):
    def flat_call(n):
        return n * n
    memoized = improved.memoize(maxsize=100)(flat_call)
    for i in range(n_calls):
        memoized(i)
    size = memoized.cache_info()["size"]
    print(f"[improved] apos {n_calls} chamadas com chaves distintas, tamanho do cache = {size} (maxsize=100)")
    return size


if __name__ == "__main__":
    print("=== original.py ===")
    r1 = test_equivalence(original.get_user_permissions, "original")
    r2 = test_race_original()
    r3 = test_growth_original()

    print()
    print("=== improved.py ===")
    i1 = test_equivalence(improved.get_user_permissions, "improved")
    i2 = test_race_improved()
    i3 = test_growth_improved()

    print()
    assert r1 is True, "esperado: original recomputa em chamada nomeada equivalente"
    assert r2 > 1, "esperado: original tem race condition (mais de 1 execucao)"
    assert r3 == 2000, "esperado: cache do original cresce sem limite"

    assert i1 is False, "esperado: improved usa cache para chamada nomeada equivalente"
    assert i2 == 1, "esperado: improved so executa a funcao 1x sob concorrencia"
    assert i3 == 100, "esperado: cache do improved fica limitado a maxsize"
    print("Resultado confirmado: os 3 problemas existem no original e foram corrigidos no improved. OK")
