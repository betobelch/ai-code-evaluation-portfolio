# Evaluation: Fetching users with `fetch` (AI-generated code)

[🇧🇷 Português](evaluation.md) · 🇺🇸 English

**Original prompt:** "write a JavaScript function that fetches the data of several users by ID from an API and
returns an array with the results."

**File under review:** `original.js`
**Overall verdict:** Looks reasonable at a glance (uses `async/await`, `forEach`, modern syntax), but has a serious
correctness bug that makes the function almost always return incomplete or empty data. Score: 3/10, because the main
bug invalidates the core functionality requested.

---

## Bugs found

### 🔴 Critical: `Array.prototype.forEach` does not wait for `async` callbacks

```js
userIds.forEach(async (id) => {
  const response = await fetch(...);
  const data = await response.json();
  users.push(data);
});

return users; // <-- runs BEFORE any push happens
```

`forEach` knows nothing about `async`/`await`: it just calls the callback for each item and **does not wait for the
Promise it returns**. That means `forEach` "fires and forgets" every `fetch` call and moves straight on to
`return users`, while `users` is still empty.

**Even worse than "always returns empty":** because the `users` array is passed by reference, the "forgotten" `fetch`
calls keep running in the background and **keep pushing items into that same array after the function has already
returned**. The observed result therefore depends on WHEN the calling code looks at the array: a non-deterministic bug
that is very hard to debug, because in quick manual tests (with a `console.log` a few milliseconds later) it may even
*look* like it works.

**Proof (`demo_async_fetch.js`):**
- When the function resolves: `0` users (should be 3).
- 50 ms later, the **same array object** already has `3` users, silently mutated after the return.

### 🟠 Medium: no HTTP error handling
`fetch` only rejects the Promise on network failures (e.g. no connection); a `404` or `500` gives
`response.ok === false`, yet `response.json()` is still called and the error body (e.g. `{"error": "user not found"}`)
is silently pushed into the array as if it were a valid user. That propagates invalid data to whoever consumes the
array, with no sign that anything went wrong.

### 🟡 Low: no explicit parallelism or order control
Even after fixing the `forEach`, the "fire several fetches and wait for all of them" approach needs `Promise.all` (or
similar) to: (a) keep the results in the SAME order as `userIds` (a `for...of` with sequential `await` would work, but
would be slower, one fetch at a time), and (b) correctly propagate the first error that occurs.

---

## Good practices applied in the fix (`fixed.js`)

- **`userIds.map(async id => ...)` + `Promise.all(...)`**: fires all requests in parallel, but the function only
  returns when ALL of them have finished, in the original order of `userIds` (`Promise.all` preserves the input order
  regardless of which `fetch` answers first).
- **Explicit `response.ok` check**: throws a descriptive error (including the ID and HTTP status) instead of silently
  pushing an error body into the results.
- **Natural error propagation**: if any fetch fails, `Promise.all` rejects immediately and the error bubbles up to the
  caller of `fetchUsers` instead of being swallowed.

## Overall score

| Criterion | Original | Fixed |
|---|---|---|
| Returns the requested data | ❌ (almost always empty/incomplete) | ✅ |
| Predictable result order | ❌ | ✅ |
| Handles HTTP errors (404/500) | ❌ | ✅ |
| Parallelism | 🟡 accidental (uncontrolled) | ✅ intentional via `Promise.all` |
| Readability | ✅ good (looks right at first sight) | ✅ good |

**Recommendation:** this is one of the most common bugs in AI-generated JavaScript: `forEach`/`map` "forgetting" that
the callback is `async` is a pattern that slips through a superficial review because the code *looks* idiomatic.
Always ask: "what happens if I remove the `async` here? Does the code still run without errors?" If it does, that is a
sign the inner `await` is not really being respected by the caller.
