"""
Versao corrigida do decorator de memoization, com as correcoes
detalhadas em evaluation.md.
"""

import functools
import inspect
import threading
from collections import OrderedDict


def memoize(maxsize=256):
    """
    Decorator de memoization thread-safe, com chave de cache canonica
    (nao sensivel a args posicionais vs. nomeados equivalentes) e
    eviction LRU para evitar crescimento ilimitado de memoria.

    Usa um lock por chave para garantir que, mesmo sob concorrencia,
    a funcao decorada so e executada UMA VEZ por chave -- outras
    threads que pedirem a mesma chave aguardam o resultado em vez de
    recalcular, mas chamadas com chaves DIFERENTES nao se bloqueiam
    entre si.

    Uso:
        @memoize()                # tamanho padrao (256 entradas)
        def minha_funcao(...): ...

        @memoize(maxsize=1000)
        def outra_funcao(...): ...
    """

    def decorator(func):
        cache = OrderedDict()
        cache_lock = threading.Lock()
        key_locks = {}
        sig = inspect.signature(func)

        def get_key_lock(key):
            with cache_lock:
                if key not in key_locks:
                    key_locks[key] = threading.Lock()
                return key_locks[key]

        def make_key(args, kwargs):
            # Usa inspect.signature.bind para normalizar de verdade
            # posicional vs. nomeado: get_user_permissions(1, ("editor",))
            # e get_user_permissions(1, roles=("editor",)) devem gerar a
            # MESMA chave, pois sao a mesma chamada logica.
            bound = sig.bind(*args, **kwargs)
            bound.apply_defaults()
            return tuple(sorted(bound.arguments.items()))

        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            key = make_key(args, kwargs)

            with cache_lock:
                if key in cache:
                    cache.move_to_end(key)
                    return cache[key]

            key_lock = get_key_lock(key)
            with key_lock:
                # Re-checa depois de conseguir o lock: outra thread pode
                # ter calculado e guardado o resultado enquanto esperavamos.
                with cache_lock:
                    if key in cache:
                        cache.move_to_end(key)
                        return cache[key]

                result = func(*args, **kwargs)

                with cache_lock:
                    cache[key] = result
                    cache.move_to_end(key)
                    if len(cache) > maxsize:
                        oldest_key, _ = cache.popitem(last=False)
                        key_locks.pop(oldest_key, None)

            return result

        wrapper.cache_clear = lambda: (cache.clear(), key_locks.clear())
        wrapper.cache_info = lambda: {"size": len(cache), "maxsize": maxsize}
        return wrapper

    return decorator


@memoize()
def get_user_permissions(user_id, roles=None):
    if roles is None:
        roles = []
    print(f"Calculando permissoes para user {user_id}...")
    permissions = set(roles)
    if user_id == 1:
        permissions.add("admin")
    return permissions


@memoize()
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)
