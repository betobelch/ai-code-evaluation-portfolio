# Avaliação: Decorator de Memoization (código gerado por IA)

🇧🇷 Português · [🇺🇸 English](evaluation.en.md)

**Prompt original:** "escreva um decorator de memoization em Python
para acelerar funções puras com argumentos simples."

**Arquivo avaliado:** `original.py`
**Veredito geral:** Funciona no caso feliz (single-thread, args
simples e sempre chamados do mesmo jeito), mas tem 3 problemas reais
que se manifestam em cenários comuns de produção. Nota: 5/10.

---

## Bugs encontrados

### 🔴 Alto — Race condition (não é thread-safe)
O padrão `if key not in cache: cache[key] = func(...)` faz um
"check-then-act" que não é atômico. Se duas threads pedirem a mesma
chave ainda não cacheada ao mesmo tempo, ambas passam pelo `if`,
ambas chamam `func()`, e a segunda simplesmente sobrescreve o
resultado da primeira.

**Impacto real:** se `func` for cara (chamada de API, query pesada,
cálculo de ML), a "otimização" de cache não impede o trabalho
duplicado exatamente no cenário onde mais importa — sob carga
concorrente. Em código que mexe com estado externo (ex.: envia um
email, debita um saldo) isso pode causar efeitos colaterais
duplicados, não só desperdício de CPU.

**Prova:** `tests_demo_memoize.py` → `test_race_original()` mostra a
função rodando 5 vezes para 5 chamadas concorrentes com a mesma
chave, quando o esperado é 1.

### 🟠 Médio — Cache cresce sem limite (vazamento de memória)
Não existe eviction. Cada combinação nova de argumentos vira uma
entrada permanente no dicionário `cache`, que nunca é limpo. Em uma
função chamada com muitos argumentos distintos ao longo do tempo
(ex.: `get_user_permissions(user_id, ...)` numa aplicação com milhões
de usuários), o processo vai consumindo memória indefinidamente.

**Prova:** `test_growth_original()` mostra o cache crescendo para
2000 entradas após 2000 chamadas distintas, sem nenhum teto.

### 🟠 Médio — Chave de cache não é canônica (falso cache miss)
A chave é construída como `str(args) + str(kwargs)`. Isso faz com que
chamadas *logicamente idênticas* — uma posicional, outra nomeada —
gerem chaves diferentes e portanto NÃO reaproveitem o cache:

```python
get_user_permissions(1, ("editor",))          # cache miss
get_user_permissions(1, roles=("editor",))    # cache miss de novo!
```

Isso não quebra a corretude (o resultado ainda está certo), mas
esvazia parcialmente o propósito do cache e pode confundir quem
espera que chamadas equivalentes sejam "vistas" como a mesma pelo
decorator.

**Prova:** `test_equivalence()` mostra "Calculando..." sendo
impresso nas duas chamadas acima, quando o esperado é só na primeira.

### 🟡 Baixo — Cheiro de código: argumento default mutável (`roles=[]`)
Neste código específico o bug clássico não chega a se manifestar
(porque a função só *lê* `roles` via `set(roles)`, nunca faz
`roles.append(...)`), mas `roles=[]` como valor default é um
anti-padrão perigoso: qualquer edição futura que mute `roles`
diretamente vai vazar estado entre chamadas que não passaram esse
argumento, porque todas elas compartilham o MESMO objeto lista criado
uma única vez na definição da função. Vale corrigir preventivamente
com `roles=None` + `if roles is None: roles = []`.

### 🟡 Baixo — `functools.wraps` ausente
O `wrapper` retornado não preserva `__name__`, `__doc__` e
`__module__` da função original. Isso quebra introspecção (debuggers,
ferramentas de documentação automática, `help(minha_funcao)` mostra
"wrapper" em vez do nome real).

---

## Boas práticas aplicadas na correção (`improved.py`)

- **Locking por chave** (não um lock global) — evita computação
  duplicada sob concorrência para a mesma chave, sem serializar
  chamadas com chaves diferentes (double-checked locking).
- **Eviction LRU com `maxsize`** via `OrderedDict` — o cache tem um
  teto configurável; entradas menos usadas recentemente são
  removidas primeiro.
- **Chave canônica via `inspect.signature(func).bind(...)`** — args
  posicionais e nomeados equivalentes são normalizados para a mesma
  chave antes de ir para o cache.
- **`functools.wraps`** preserva metadados da função original.
- **`roles=None` como sentinel** em vez de `roles=[]`.
- **API de introspecção** (`cache_info()`, `cache_clear()`) — útil
  para debugging e testes, no mesmo espírito de `functools.lru_cache`.

## Trade-off aceito (documentado, não escondido)

A chave canônica agora exige que os argumentos sejam **hasháveis**
(assim como `functools.lru_cache` da própria stdlib exige). Isso é
uma mudança de comportamento em relação ao original, que aceitava
qualquer coisa via `str()`. Na prática, isso raramente é um problema
real — e quando é, o chamador deveria passar uma tupla em vez de uma
lista de qualquer forma, já que "argumentos mutáveis usados como
chave de cache" é, em si, um padrão arriscado (o resultado cacheado
pode ficar desatualizado se o objeto mutável for alterado depois).

## Nota geral

| Critério | Original | Corrigido |
|---|---|---|
| Corretude no caso feliz | ✅ | ✅ |
| Thread-safety | ❌ | ✅ |
| Uso de memória limitado | ❌ | ✅ (configurável) |
| Chave de cache canônica | ❌ | ✅ |
| Preserva metadados (`functools.wraps`) | ❌ | ✅ |
| Legibilidade | 🟡 boa | 🟡 boa (mais código, mas comentado) |

**Recomendação:** para a maioria dos casos de uso simples e
single-threaded, considerar simplesmente `functools.lru_cache` da
stdlib em vez de reinventar o decorator — ele já resolve os 3 bugs
acima (exceto que também não é 100% livre de race condition entre
threads, vale checar a documentação da versão do Python em uso). Um
decorator customizado só se justifica se for preciso um controle
mais fino (ex.: TTL de cache, métricas, chaves compostas complexas).
