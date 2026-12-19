<div align="center">

# AI-generated code evaluation

**Code reviews of code produced by AI assistants: the original code untouched, the fixed version, an explanation of each bug with its severity and an executable script that proves both the bug and the fix.**

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=flat-square&logo=javascript&logoColor=black)
![SQL](https://img.shields.io/badge/SQL-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Proofs](https://img.shields.io/badge/proofs-4%2F4%20passing-2EA043?style=flat-square)
[![MIT License](https://img.shields.io/badge/license-MIT-blue?style=flat-square)](LICENSE)

[🇧🇷 Português](README.md) · 🇺🇸 English

</div>

## The problem

AI assistants write code that runs on the first try, uses modern syntax and looks idiomatic. That is exactly what
makes their bugs dangerous: they are not in the syntax but in what the code does under concurrency, with malformed
input, at volume or around date edge cases. In a quick review everything "looks right". And a review that only
states "this has a bug" in prose convinces nobody: you have to show the bug happening.

## The solution

Four evaluations in code review format, each starting from a realistic prompt, with:

- **`original`:** the generated code, without any changes.
- **`fixed` / `improved`:** the corrected version, with good practices applied.
- **`evaluation.en.md`:** the full review: bugs by severity, real impact, fix, trade-offs and score.
- **An executable proof** that runs the original and the fix side by side and ends with an `assert`. If the behavior changes, the script fails instead of lying.

Every score follows a [rubric with six weighted criteria](scoring-rubric.en.md) (correctness, robustness, security,
performance, good practices and adherence to the request).

| # | Topic | Main bug | Category | Score |
|---|------|----------------|-----------|------|
| 1 | [Memoization decorator (Python)](evaluations/01-python-memoize-decorator/evaluation.en.md) | Race condition + unbounded cache + non-canonical key | Concurrency / performance | 5/10 |
| 2 | [Fetching users (async JavaScript)](evaluations/02-javascript-async-fetch/evaluation.en.md) | `forEach` doesn't await an `async` callback: resolves with incomplete data | Correctness / async | 3/10 |
| 3 | [Monthly report (SQL)](evaluations/03-sql-monthly-report/evaluation.en.md) | Disguised `INNER JOIN` ignores a prompt requirement + compares only the month, not the year | Business logic / requirements | 3/10 |
| 4 | [Sign-up validation (Python)](evaluations/04-python-input-validation/evaluation.en.md) | Crashes on missing fields or wrong types instead of rejecting | Robustness / security (DoS) | 2/10 |

## Tech stack

Python 3 (standard library: `threading`, `inspect`, `sqlite3`), JavaScript (Node.js) and SQL (proven on SQLite, with
adapted syntax and the same logic).

## Results

- **4 out of 4 proofs passing:** each script confirms the bug exists in the original and is gone in the fixed version.
- **Bugs a linter won't catch:** none of the problems is a syntax issue; they only show up with deliberate testing (5 concurrent calls running the function 5 times, the cache growing to 2,000 entries, last year's order inflating the report, 5 malformed inputs crashing the validator).
- **An observed pattern**, documented in the [rubric](scoring-rubric.en.md): AI code almost always gets the happy path right and fails on concurrency, malformed input, explicit requirements left out and date edge cases. It works as a checklist for reviewing any AI-generated code.

## Running the proofs

```bash
cd evaluations/01-python-memoize-decorator && python tests_demo_memoize.py
cd evaluations/02-javascript-async-fetch   && node demo_async_fetch.js
cd evaluations/03-sql-monthly-report       && python demo_report.py
cd evaluations/04-python-input-validation  && python demo_validation.py
```

No external dependencies: Python 3 and Node.js are enough. Code comments and script output are in Portuguese.

## Project structure

```
scoring-rubric.en.md           scoring rubric and recurring bug patterns
evaluations/
  01-python-memoize-decorator/
    original.py                generated code, untouched
    improved.py                fixed version
    tests_demo_memoize.py      executable proof
    evaluation.en.md           full review (evaluation.md in Portuguese)
  02-javascript-async-fetch/   original.js, fixed.js, demo_async_fetch.js
  03-sql-monthly-report/       original.sql, fixed.sql, demo_report.py (SQLite)
  04-python-input-validation/  original.py, fixed.py, demo_validation.py
```

## License

[MIT](LICENSE).

---

<div align="center">

Made by **Roberto Belchior** · [Bit & Traço](https://any.bittracos.workers.dev)

</div>
