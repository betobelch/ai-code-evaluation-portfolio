# Rubric for evaluating AI-generated code

[🇧🇷 Português](scoring-rubric.md) · 🇺🇸 English

The rubric used to score each example in this portfolio (0–10), designed specifically around the most common error
patterns in code produced by AI assistants.

## Criteria (relative weight in parentheses)

1. **Functional correctness (weight 3):** does the code do what was asked, in every case, not only on the happy path?
   Subtle logic bugs (off-by-one, race conditions, wrong type comparisons) belong here.

2. **Robustness to invalid or unexpected input (weight 2):** does the code throw unhandled exceptions, or does it
   gracefully handle missing fields, wrong types, null values, empty lists/dicts? AI-generated code tends to assume
   the "happy path" more often than code written by experienced humans, because the model tends to optimize for the
   most likely example in the prompt, not for edge cases.

3. **Security (weight 2):** is there an obvious attack surface (SQL/command injection, XSS, insecure deserialization,
   hardcoded secrets, insufficient validation at a trust boundary)?

4. **Performance/scalability (weight 1):** does the code have reasonable complexity for the expected data volume
   (avoiding N+1 queries, non-sargable functions in queries, unnecessary copies, unsuitable data structures)?

5. **Good practices / maintainability (weight 1):** clear names, preserved metadata (`functools.wraps`, etc.), no known
   anti-patterns (mutable default arguments, magic numbers, etc.), specific rather than generic error handling.

6. **Adherence to the request (weight 1):** when the prompt has an explicit requirement (e.g. "including customers
   who haven't bought anything yet"), does the code meet it literally, or was it silently ignored or misread?

## How to use it

For each criterion, score 0 (complete failure), 1 (partial / fails on edge cases) or 2 (meets it well), multiply by
the weight, add up, and normalize to 0–10. It is a calibration tool for comparing the examples in this portfolio, not
a rigid formula.

## Recurring bug patterns observed in the 4 examples

An interesting pattern across the 4 examples in this portfolio: none of the bugs found is a syntax error or something
a linter would catch. All the code runs without errors on the happy path. The real bugs are in:

- **Assuming input will always be well-behaved** (example 4: a validation function that crashes on what it should
  validate).
- **Misapplied concurrency/async patterns** (examples 1 and 2: a cache without a lock, `forEach` with an unawaited
  `async` callback).
- **Explicit requirements in the prompt being partly ignored** by the implementation (example 3: "including customers
  with no purchases" not implemented despite being in the request).
- **Time/state edge cases** (example 3: comparing the month without considering the year).

This is the most important pattern for anyone reviewing AI-generated code: the code almost always "looks right" and
runs without errors in the obvious manual test. The bugs show up under volume, concurrency, malformed input or time
edge cases, which take deliberate testing to uncover (which is why every example in this portfolio comes with an
executable demo script, not just a written explanation).
