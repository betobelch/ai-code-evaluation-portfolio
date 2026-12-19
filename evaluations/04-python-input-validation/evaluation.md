# Avaliação: Validação de Cadastro de Usuário (código gerado por IA)

🇧🇷 Português · [🇺🇸 English](evaluation.en.md)

**Prompt original:** "escreva uma função de validação para o cadastro
de um novo usuário numa API: recebe um dict com 'email', 'age' e
'website', e retorna se é válido."

**Arquivo avaliado:** `original.py`
**Veredito geral:** Funciona apenas no "caminho feliz" onde todos os
campos existem e têm o tipo certo. Como é literalmente uma função de
**validação de entrada não confiável** (o próprio propósito é lidar
com dados que podem estar errados), ela falha exatamente no cenário
para o qual foi escrita. Nota: 2/10 — uma função de validação que
crasha com entrada inválida é pior do que nenhuma validação, porque
dá falsa sensação de segurança.

---

## Bugs encontrados

### 🔴 Crítico — Crasha com campos ausentes (`KeyError`/`TypeError` não tratado)

```python
if "@" not in email:   # email pode ser None se a chave nao existir
```

`data.get("email")` retorna `None` quando a chave não existe — e
`"@" not in None` lança `TypeError`, não `False`. O mesmo vale para
`age`: `None < 0` também lança `TypeError`. Isso significa que
**qualquer requisição que esqueça um campo obrigatório derruba a
função com uma exceção não tratada**, o que numa API tipicamente vira
um erro 500 (ou, pior, um stack trace vazando detalhes internos para
o cliente, se o framework não tratar isso).

**Impacto de segurança:** uma função de validação que crasha em vez
de rejeitar é um vetor de negação de serviço (DoS) trivial — um
atacante só precisa mandar requisições com campos faltando ou tipos
errados repetidamente.

**Prova (`demo_validation.py`):** os 5 casos de entrada malformada
testados (`email` ausente, `age` ausente, `age` como string, `email`
`None` explícito, `data` que nem é um dict) **crasham todos** na
versão original.

### 🔴 Crítico — Nenhuma checagem de tipo (`age` como string, `data` não sendo dict, etc.)
A função assume implicitamente que `data` é sempre um `dict` bem
formado com os tipos "certos" — mas isso é exatamente o que uma
função de validação NÃO pode assumir. `age` vindo como string (comum
quando os dados vêm de um formulário HTML ou querystring) já quebra a
comparação `age < 0`.

### 🟠 Médio — Validação de email fraca demais
`"@" not in email` aceita praticamente qualquer string com um `@` em
qualquer posição: `"@"`, `"a@"`, `"@@@"`, `"oi @ mundo"` — todos
passam. Isso não impede cadastros com emails claramente inválidos, e
combinado com falta de validação em outros pontos do sistema, pode
alimentar dados sujos no banco (ou, em cenários piores, interagir mal
com código downstream que assume um formato de email minimamente
sensato).

### 🟡 Baixo — Regex de website incompleta
`r"^https?://.*"` aceita `"https://"` sozinho (sem domínio nenhum
depois) como "válido". Não valida que existe um domínio de verdade
após o esquema.

### 🟡 Baixo — Nenhum limite de tamanho
Nem `email` nem `website` têm limite máximo de caracteres. Strings
absurdamente longas passam pela validação e vão parar no banco de
dados, sem necessidade prática (RFC 5321 recomenda um limite de 254
caracteres para endereços de email, por exemplo).

---

## Boas práticas aplicadas na correção (`fixed.py`)

- **Checagem de tipo explícita em cada campo** (`isinstance`) antes
  de qualquer operação — falha para `False`, nunca para uma exceção.
- **Guarda de tipo em `data`** logo no início (`isinstance(data,
  dict)`), para o caso de a função inteira receber algo inesperado.
- **`isinstance(age, bool)` excluído explicitamente** — em Python,
  `bool` é subtipo de `int`, então `isinstance(True, int)` é `True`;
  sem essa checagem, `{"email": ..., "age": True}` passaria como
  idade válida (`1`), o que não faz sentido semântico.
- **Regex de email e website mais completas**, com limite de tamanho
  explícito nos dois campos.
- **Contrato "nunca lança exceção para entrada inválida"** — o
  comportamento de uma função de validação de fronteira (boundary)
  deve ser sempre "retorna um veredito", nunca "propaga uma exceção
  interna", porque o objetivo dela é justamente lidar com dado não
  confiável.

## Nota geral

| Critério | Original | Corrigido |
|---|---|---|
| Lida com campos ausentes sem crashar | ❌ | ✅ |
| Lida com tipos errados sem crashar | ❌ | ✅ |
| Rejeita `data` que não é dict | ❌ | ✅ |
| Validação de email minimamente robusta | ❌ | ✅ |
| Limite de tamanho nos campos | ❌ | ✅ |

**Recomendação:** para funções de validação de entrada geradas por
IA, o teste mais importante não é "ela aceita dados bons?" — é "ela
sobrevive a dados ruins sem explodir?". Vale sempre testar
explicitamente: campos ausentes, `None` no lugar de cada campo, tipos
trocados (string no lugar de número e vice-versa), e o objeto raiz
sendo algo completamente diferente de um dict. Em produção, considere
também usar uma biblioteca madura de validação (ex.: `pydantic`) em
vez de checagens manuais — ela cobre esses casos de borda por padrão.
