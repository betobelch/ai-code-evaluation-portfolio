<div align="center">

# Avaliação de código gerado por IA

**Code reviews de código produzido por assistentes de IA: o código original sem alterações, a versão corrigida, a explicação de cada bug com severidade e um script executável que prova o bug e a correção.**

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=flat-square&logo=javascript&logoColor=black)
![SQL](https://img.shields.io/badge/SQL-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Provas](https://img.shields.io/badge/provas-4%2F4%20passando-2EA043?style=flat-square)
[![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-blue?style=flat-square)](LICENSE)

🇧🇷 Português · [🇺🇸 English](README.en.md)

</div>

## O problema

Assistentes de IA escrevem código que roda de primeira, usa sintaxe moderna e parece idiomático. É exatamente isso
que torna os bugs perigosos: eles não estão na sintaxe, estão no que o código faz sob concorrência, com entrada
malformada, com muitos dados ou em casos de borda de data. Numa revisão rápida, tudo "parece certo". E uma revisão
que só afirma "isso tem um bug" em texto não convence ninguém: é preciso mostrar o bug acontecendo.

## A solução

Quatro avaliações no formato de code review, cada uma a partir de um prompt realista, com:

- **`original`:** o código gerado, sem nenhuma alteração.
- **`fixed` / `improved`:** a versão corrigida, com as boas práticas aplicadas.
- **`evaluation.md`:** o review completo: bugs por severidade, impacto real, correção, trade-offs e nota.
- **Uma prova executável** que roda o original e o corrigido lado a lado e termina com um `assert`. Se o comportamento mudar, o script falha em vez de mentir.

Todas as notas seguem uma [rubrica com seis critérios ponderados](scoring-rubric.md) (corretude, robustez,
segurança, performance, boas práticas e aderência ao pedido).

| # | Tema | Bug principal | Categoria | Nota |
|---|------|----------------|-----------|------|
| 1 | [Decorator de memoization (Python)](evaluations/01-python-memoize-decorator/evaluation.md) | Race condition + cache sem limite + chave não canônica | Concorrência / performance | 5/10 |
| 2 | [Busca de usuários (JavaScript async)](evaluations/02-javascript-async-fetch/evaluation.md) | `forEach` não espera callback `async`: resolve com dados incompletos | Corretude / assincronia | 3/10 |
| 3 | [Relatório mensal (SQL)](evaluations/03-sql-monthly-report/evaluation.md) | `INNER JOIN` disfarçado ignora requisito do prompt + compara só o mês, não o ano | Lógica de negócio / requisitos | 3/10 |
| 4 | [Validação de cadastro (Python)](evaluations/04-python-input-validation/evaluation.md) | Quebra com campos ausentes ou tipo errado em vez de rejeitar | Robustez / segurança (DoS) | 2/10 |

## Tecnologias

Python 3 (biblioteca padrão: `threading`, `inspect`, `sqlite3`), JavaScript (Node.js) e SQL (provado em SQLite, com
a sintaxe adaptada e a mesma lógica).

## Resultado

- **4 de 4 provas passando:** cada script confirma que o bug existe no original e some na versão corrigida.
- **Bugs que um linter não pega:** nenhum dos problemas é de sintaxe; todos aparecem só com teste deliberado (5 chamadas concorrentes executando a função 5 vezes, cache crescendo para 2.000 entradas, pedido do ano passado inflando o relatório, 5 entradas malformadas derrubando a validação).
- **Um padrão observado**, documentado na [rubrica](scoring-rubric.md): o código de IA quase sempre acerta o caminho feliz e erra em concorrência, entrada malformada, requisitos explícitos ignorados e casos de borda de data. Serve como checklist para revisar qualquer código gerado por IA.

## Como rodar as provas

```bash
cd evaluations/01-python-memoize-decorator && python tests_demo_memoize.py
cd evaluations/02-javascript-async-fetch   && node demo_async_fetch.js
cd evaluations/03-sql-monthly-report       && python demo_report.py
cd evaluations/04-python-input-validation  && python demo_validation.py
```

Não há dependências externas: basta Python 3 e Node.js.

## Estrutura

```
scoring-rubric.md              rubrica de pontuação e padrões de bug recorrentes
evaluations/
  01-python-memoize-decorator/
    original.py                código gerado, sem alterações
    improved.py                versão corrigida
    tests_demo_memoize.py      prova executável
    evaluation.md              review completo (evaluation.en.md em inglês)
  02-javascript-async-fetch/   original.js, fixed.js, demo_async_fetch.js
  03-sql-monthly-report/       original.sql, fixed.sql, demo_report.py (SQLite)
  04-python-input-validation/  original.py, fixed.py, demo_validation.py
```

## Licença

[MIT](LICENSE).

---

<div align="center">

Feito por **Roberto Belchior** · [Bit & Traço](https://any.bittracos.workers.dev)

</div>
