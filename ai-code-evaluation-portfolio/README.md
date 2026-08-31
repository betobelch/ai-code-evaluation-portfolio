# AI Code Evaluation Portfolio

Portfólio de avaliações de código gerado por IA (prompts realistas de
ChatGPT/Copilot-style), no formato de code review: cada exemplo tem o
código gerado sem alterações, uma versão corrigida, e uma explicação
detalhada dos bugs (com severidade), boas práticas aplicadas na
correção, e uma nota final.

Todo bug listado é **provado com um script executável** que roda e
mostra o comportamento incorreto na versão original e o comportamento
correto na versão corrigida — não é só uma alegação em texto.

## Estrutura

```
ai-code-evaluation-portfolio/
├── scoring-rubric.md              # rubrica usada para pontuar cada exemplo
└── evaluations/
    ├── 01-python-memoize-decorator/
    │   ├── original.py            # código gerado, sem alterações
    │   ├── improved.py            # versão corrigida
    │   ├── tests_demo_memoize.py  # prova executável dos bugs e das correções
    │   └── evaluation.md          # review completo
    ├── 02-javascript-async-fetch/
    │   ├── original.js
    │   ├── fixed.js
    │   ├── demo_async_fetch.js
    │   └── evaluation.md
    ├── 03-sql-monthly-report/
    │   ├── original.sql
    │   ├── fixed.sql
    │   ├── demo_report.py         # prova em SQLite (sintaxe adaptada, mesma lógica)
    │   └── evaluation.md
    └── 04-python-input-validation/
        ├── original.py
        ├── fixed.py
        ├── demo_validation.py
        └── evaluation.md
```

## Resumo dos 4 exemplos

| # | Tema | Bug principal | Categoria | Nota |
|---|------|----------------|-----------|------|
| 1 | Decorator de memoization (Python) | Race condition + cache sem limite + chave não canônica | Concorrência / performance | 5/10 |
| 2 | Busca de usuários (JavaScript async) | `forEach` não espera callback `async` — resolve com dados incompletos | Corretude / assincronia | 3/10 |
| 3 | Relatório mensal (SQL) | `INNER JOIN` disfarçado ignora requisito do prompt + compara só mês, não ano | Lógica de negócio / requisitos | 3/10 |
| 4 | Validação de cadastro (Python) | Crasha com campos ausentes/tipo errado em vez de rejeitar | Robustez / segurança (DoS) | 2/10 |

## Como rodar as provas

```bash
# Exemplo 1 (Python)
cd evaluations/01-python-memoize-decorator
python3 tests_demo_memoize.py

# Exemplo 2 (JavaScript / Node)
cd evaluations/02-javascript-async-fetch
node demo_async_fetch.js

# Exemplo 3 (SQL, demonstrado via SQLite)
cd evaluations/03-sql-monthly-report
python3 demo_report.py

# Exemplo 4 (Python)
cd evaluations/04-python-input-validation
python3 demo_validation.py
```

Cada script termina com um `assert` final confirmando que o bug
existe no original e foi corrigido na versão melhorada — se algo
mudar no ambiente e o comportamento divergir, o script falha
ruidosamente em vez de mentir silenciosamente.

## Ver também

`scoring-rubric.md` documenta os critérios usados para pontuar cada
exemplo, e traz uma seção sobre os **padrões de bug recorrentes**
observados nos 4 exemplos — útil como checklist rápido para revisar
qualquer código gerado por IA no futuro.
