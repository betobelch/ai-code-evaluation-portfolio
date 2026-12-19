# Avaliação: Busca de Usuários com `fetch` (código gerado por IA)

🇧🇷 Português · [🇺🇸 English](evaluation.en.md)

**Prompt original:** "escreva uma função em JavaScript que busca os
dados de vários usuários por ID a partir de uma API e retorna um
array com os resultados."

**Arquivo avaliado:** `original.js`
**Veredito geral:** Parece razoável a olho nu (usa `async/await`,
`forEach`, sintaxe moderna), mas tem um bug de corretude grave que
faz a função quase sempre retornar dados incompletos ou vazios. Nota:
3/10 — o bug principal invalida a funcionalidade central pedida.

---

## Bugs encontrados

### 🔴 Crítico — `Array.prototype.forEach` não espera callbacks `async`

```js
userIds.forEach(async (id) => {
  const response = await fetch(...);
  const data = await response.json();
  users.push(data);
});

return users; // <-- executa ANTES de qualquer push acontecer
```

`forEach` não sabe nada sobre `async`/`await` — ele apenas chama o
callback para cada item e **não espera a Promise retornada por ele**.
Isso significa que `forEach` "dispara e esquece" todas as chamadas de
`fetch` e continua imediatamente para a linha `return users`, quando
`users` ainda está vazio.

**Ainda pior do que "sempre retorna vazio":** como o array `users` é
passado por referência, as chamadas de `fetch` "esquecidas" continuam
rodando em segundo plano e **continuam empurrando itens nesse mesmo
array depois que a função já retornou**. Isso significa que o
resultado observado depende de QUANDO o código que chamou a função
olha para o array — um bug não-determinístico e muito difícil de
depurar, porque em testes manuais rápidos (com um `console.log`
alguns milissegundos depois) pode até *parecer* que funciona.

**Prova (`demo_async_fetch.js`):**
- No momento em que a função resolve: `0` usuários (deveria ser 3).
- 50ms depois, o **mesmo objeto array** já tem `3` usuários — mutado
  silenciosamente após o retorno.

### 🟠 Médio — Nenhum tratamento de erro HTTP
`fetch` só rejeita a Promise em falhas de rede (ex.: sem conexão); um
`404` ou `500` retornam `response.ok === false`, mas ainda assim
`response.json()` é chamado e o corpo de erro (ex.: `{"error": "user
not found"}`) é silenciosamente inserido no array como se fosse um
usuário válido. Isso propaga dados inválidos para quem consome o
array, sem nenhum sinal de que algo deu errado.

### 🟡 Baixo — Sem paralelismo explícito nem controle de ordem
Mesmo corrigindo o `forEach`, a abordagem "dispara vários fetches e
espera todos" precisa ser feita com `Promise.all` (ou similar) para:
(a) garantir que os resultados fiquem na MESMA ordem de `userIds`
(um `for...of` com `await` sequencial funcionaria, mas seria mais
lento, um fetch de cada vez), e (b) propagar corretamente o primeiro
erro que ocorrer.

---

## Boas práticas aplicadas na correção (`fixed.js`)

- **`userIds.map(async id => ...)` + `Promise.all(...)`** — dispara
  todas as buscas em paralelo, mas a função só retorna quando TODAS
  tiverem terminado, na ordem original de `userIds` (`Promise.all`
  preserva a ordem dos itens de entrada, independente de qual
  `fetch` responde primeiro).
- **Checagem explícita de `response.ok`** — lança um erro descritivo
  (incluindo o ID e o status HTTP) em vez de inserir silenciosamente
  um corpo de erro no array de resultados.
- **Propagação natural de erro** — se qualquer fetch falhar,
  `Promise.all` rejeita imediatamente e o erro sobe para quem chamou
  `fetchUsers`, em vez de ser engolido.

## Nota geral

| Critério | Original | Corrigido |
|---|---|---|
| Retorna os dados pedidos | ❌ (quase sempre vazio/incompleto) | ✅ |
| Ordem dos resultados previsível | ❌ | ✅ |
| Trata erros HTTP (404/500) | ❌ | ✅ |
| Paralelismo | 🟡 acidental (sem controle) | ✅ intencional via `Promise.all` |
| Legibilidade | ✅ boa (parece certo à primeira vista) | ✅ boa |

**Recomendação:** este é um dos bugs mais comuns em código
JavaScript gerado por IA — `forEach`/`map` "esquecendo" de que o
callback é `async` é um padrão que passa despercebido em review
superficial porque o código *parece* idiomático. Vale sempre
perguntar: "o que acontece se eu remover o `async` daqui? o código
ainda compila e roda sem erros?" — se sim, é sinal de que o `await`
interno não está realmente sendo respeitado por quem chama.
