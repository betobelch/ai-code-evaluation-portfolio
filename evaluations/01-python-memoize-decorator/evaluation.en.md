# Evaluation: Memoization decorator (AI-generated code)

[🇧🇷 Português](evaluation.md) · 🇺🇸 English

**Original prompt:** "write a memoization decorator in Python to speed up pure functions with simple arguments."

**File under review:** `original.py`
**Overall verdict:** Works on the happy path (single thread, simple arguments, always called the same way), but has 3
real problems that show up in common production scenarios. Score: 5/10.

---

## Bugs found

### 🔴 High: race condition (not thread-safe)
The `if key not in cache: cache[key] = func(...)` pattern is a non-atomic "check-then-act". If two threads ask for the
same uncached key at the same time, both get past the `if`, both call `func()`, and the second simply overwrites the
first one's result.

**Real impact:** if `func` is expensive (API call, heavy query, ML computation), the cache "optimization" fails to
prevent duplicate work in exactly the scenario where it matters most: under concurrent load. In code that touches
external state (e.g. sends an email, debits a balance) this can cause duplicated side effects, not just wasted CPU.

**Proof:** `tests_demo_memoize.py` → `test_race_original()` shows the function running 5 times for 5 concurrent calls
with the same key, when 1 is expected.

### 🟠 Medium: unbounded cache growth (memory leak)
There is no eviction. Every new combination of arguments becomes a permanent entry in the `cache` dictionary, which is
never cleared. For a function called with many distinct arguments over time (e.g. `get_user_permissions(user_id, ...)`
in an application with millions of users), the process keeps consuming memory indefinitely.

**Proof:** `test_growth_original()` shows the cache growing to 2000 entries after 2000 distinct calls, with no ceiling.

### 🟠 Medium: non-canonical cache key (false cache miss)
The key is built as `str(args) + str(kwargs)`. That makes *logically identical* calls (one positional, one keyword)
produce different keys, so they do NOT reuse the cache:

```python
get_user_permissions(1, ("editor",))          # cache miss
get_user_permissions(1, roles=("editor",))    # cache miss again!
```

This does not break correctness (the result is still right), but it partly defeats the purpose of the cache and can
confuse anyone who expects equivalent calls to be "seen" as the same by the decorator.

**Proof:** `test_equivalence()` shows "Calculando..." (computing) printed for both calls above, when it should only
appear for the first.

### 🟡 Low: code smell, mutable default argument (`roles=[]`)
In this particular code the classic bug does not actually trigger (the function only *reads* `roles` via `set(roles)`
and never does `roles.append(...)`), but `roles=[]` as a default is a dangerous anti-pattern: any future edit that
mutates `roles` directly will leak state between calls that did not pass that argument, because they all share the
SAME list object created once when the function was defined. Worth fixing preemptively with `roles=None` +
`if roles is None: roles = []`.

### 🟡 Low: missing `functools.wraps`
The returned `wrapper` does not preserve the original function's `__name__`, `__doc__` and `__module__`. That breaks
introspection (debuggers, documentation tools, and `help(my_function)` shows "wrapper" instead of the real name).

---

## Good practices applied in the fix (`improved.py`)

- **Per-key locking** (not a global lock): prevents duplicate computation under concurrency for the same key without
  serializing calls with different keys (double-checked locking).
- **LRU eviction with `maxsize`** via `OrderedDict`: the cache has a configurable ceiling; least recently used entries
  are evicted first.
- **Canonical key via `inspect.signature(func).bind(...)`**: equivalent positional and keyword arguments are
  normalized to the same key before hitting the cache.
- **`functools.wraps`** preserves the original function's metadata.
- **`roles=None` as a sentinel** instead of `roles=[]`.
- **Introspection API** (`cache_info()`, `cache_clear()`): useful for debugging and tests, in the spirit of
  `functools.lru_cache`.

## Accepted trade-off (documented, not hidden)

The canonical key now requires arguments to be **hashable** (just as the standard library's `functools.lru_cache`
does). That is a behavior change from the original, which accepted anything through `str()`. In practice this is
rarely a real problem, and when it is, the caller should pass a tuple instead of a list anyway, since "mutable
arguments used as a cache key" is a risky pattern in itself (the cached result can go stale if the mutable object is
changed later).

## Overall score

| Criterion | Original | Fixed |
|---|---|---|
| Correct on the happy path | ✅ | ✅ |
| Thread safety | ❌ | ✅ |
| Bounded memory use | ❌ | ✅ (configurable) |
| Canonical cache key | ❌ | ✅ |
| Preserves metadata (`functools.wraps`) | ❌ | ✅ |
| Readability | 🟡 good | 🟡 good (more code, but commented) |

**Recommendation:** for most simple, single-threaded use cases, consider just using the standard library's
`functools.lru_cache` instead of reinventing the decorator: it already solves the 3 bugs above (except that it is not
100% free of races between threads either; check the documentation for your Python version). A custom decorator is
only justified when finer control is needed (e.g. cache TTL, metrics, complex composite keys).
