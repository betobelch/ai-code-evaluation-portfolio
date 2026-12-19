# Evaluation: User sign-up validation (AI-generated code)

[🇧🇷 Português](evaluation.md) · 🇺🇸 English

**Original prompt:** "write a validation function for a new user sign-up in an API: it receives a dict with 'email',
'age' and 'website', and returns whether it is valid."

**File under review:** `original.py`
**Overall verdict:** Works only on the "happy path" where every field exists and has the right type. Since it is
literally a function for **validating untrusted input** (its whole purpose is to deal with data that may be wrong), it
fails in exactly the scenario it was written for. Score: 2/10, because a validation function that crashes on invalid
input is worse than no validation at all: it gives a false sense of safety.

---

## Bugs found

### 🔴 Critical: crashes on missing fields (unhandled `KeyError`/`TypeError`)

```python
if "@" not in email:   # email can be None if the key does not exist
```

`data.get("email")` returns `None` when the key is missing, and `"@" not in None` raises `TypeError` instead of
returning `False`. The same goes for `age`: `None < 0` also raises `TypeError`. That means **any request that omits a
required field brings the function down with an unhandled exception**, which in an API usually becomes a 500 error
(or, worse, a stack trace leaking internal details to the client, if the framework doesn't handle it).

**Security impact:** a validation function that crashes instead of rejecting is a trivial denial-of-service (DoS)
vector: an attacker only needs to keep sending requests with missing fields or wrong types.

**Proof (`demo_validation.py`):** all 5 malformed inputs tested (missing `email`, missing `age`, `age` as a string,
explicit `None` for `email`, `data` that isn't even a dict) **crash** the original version.

### 🔴 Critical: no type checking (`age` as a string, `data` not being a dict, etc.)
The function implicitly assumes `data` is always a well-formed `dict` with the "right" types, but that is exactly what
a validation function CANNOT assume. `age` arriving as a string (common when data comes from an HTML form or a query
string) already breaks the `age < 0` comparison.

### 🟠 Medium: email validation far too weak
`"@" not in email` accepts practically any string with an `@` anywhere: `"@"`, `"a@"`, `"@@@"`, `"hi @ world"` all
pass. It does not stop sign-ups with clearly invalid emails and, combined with missing validation elsewhere in the
system, can feed dirty data into the database (or, in worse scenarios, interact badly with downstream code that
assumes a minimally sane email format).

### 🟡 Low: incomplete website regex
`r"^https?://.*"` accepts `"https://"` on its own (no domain at all) as "valid". It does not check that there is a
real domain after the scheme.

### 🟡 Low: no length limit
Neither `email` nor `website` has a maximum length. Absurdly long strings pass validation and end up in the database
for no practical reason (RFC 5321 recommends a limit of 254 characters for email addresses, for example).

---

## Good practices applied in the fix (`fixed.py`)

- **Explicit type check on every field** (`isinstance`) before any operation: it fails to `False`, never to an
  exception.
- **Type guard on `data`** right at the start (`isinstance(data, dict)`), in case the function receives something
  unexpected altogether.
- **`isinstance(age, bool)` explicitly excluded**: in Python, `bool` is a subtype of `int`, so
  `isinstance(True, int)` is `True`; without this check, `{"email": ..., "age": True}` would pass as a valid age (`1`),
  which makes no semantic sense.
- **More complete email and website regexes**, with an explicit length limit on both fields.
- **"Never raises for invalid input" contract**: a boundary validation function should always "return a verdict",
  never "propagate an internal exception", because its job is precisely to handle untrusted data.

## Overall score

| Criterion | Original | Fixed |
|---|---|---|
| Handles missing fields without crashing | ❌ | ✅ |
| Handles wrong types without crashing | ❌ | ✅ |
| Rejects `data` that is not a dict | ❌ | ✅ |
| Minimally robust email validation | ❌ | ✅ |
| Field length limits | ❌ | ✅ |

**Recommendation:** for AI-generated input validation functions, the most important test is not "does it accept good
data?" but "does it survive bad data without blowing up?". Always test explicitly: missing fields, `None` in place of
each field, swapped types (string instead of number and vice versa), and the root object being something entirely
different from a dict. In production, also consider a mature validation library (e.g. `pydantic`) instead of manual
checks: it covers these edge cases by default.
