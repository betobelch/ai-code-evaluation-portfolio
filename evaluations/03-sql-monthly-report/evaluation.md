# Avaliação: Query de Relatório Mensal (código gerado por IA)

🇧🇷 Português · [🇺🇸 English](evaluation.en.md)

**Prompt original:** "escreva uma query SQL que mostra o total gasto
por cada cliente no mês atual, incluindo clientes que ainda não
compraram nada."

**Arquivo avaliado:** `original.sql`
**Veredito geral:** A query roda sem erro de sintaxe e "parece"
correta, mas viola diretamente um requisito explícito do prompt
(clientes sem compras) e tem dois bugs de lógica de negócio que
inflam os números do relatório. Nota: 3/10 — um relatório financeiro
com números errados é pior do que nenhum relatório.

---

## Bugs encontrados

### 🔴 Crítico — Ignora o requisito explícito "incluindo clientes que ainda não compraram nada"

```sql
FROM customers c, orders o
WHERE c.id = o.customer_id
```

Isso é um `INNER JOIN` disfarçado de sintaxe antiga (`FROM a, b WHERE
...`). Um `INNER JOIN` só retorna linhas onde existe correspondência
nas duas tabelas — ou seja, clientes sem nenhum pedido **desaparecem
do resultado inteiro**, exatamente o requisito que o prompt pediu
explicitamente para incluir.

**Correção:** `LEFT JOIN customers → orders`, para que todo cliente
apareça mesmo sem pedidos (com `total_spent = 0` via `COALESCE`).

**Prova (`demo_report.py`):** a cliente "Carla", sem nenhum pedido,
simplesmente não aparece no resultado da query original.

### 🔴 Crítico — Compara só o mês, ignora o ano

```sql
MONTH(o.created_at) = MONTH(CURRENT_DATE)
```

`MONTH()` extrai só o número do mês (1–12). Um pedido de novembro de
2022 tem o mesmo `MONTH()` que um pedido de novembro de 2024 — a
query não filtra por ano, então **todo histórico de anos anteriores
no mesmo mês entra na soma do "mês atual"**. Em uma tabela de pedidos
com vários anos de histórico, isso pode inflar o relatório em ordens
de magnitude.

**Correção:** comparar por intervalo de datas explícito (`>= início
do mês` e `< início do próximo mês`), que também é mais eficiente —
ver a nota de performance abaixo.

**Prova:** no dataset de teste, um pedido de R$999 feito no mesmo mês
do ANO PASSADO entra incorretamente na soma do cliente "Bruno".

### 🟠 Médio — Soma pedidos cancelados/pendentes/reembolsados como "gasto"

A query soma `total_amount` de **todos** os pedidos que caem no mês,
sem filtrar por `status`. Um pedido `cancelled` ou `refunded` não
representa dinheiro que o cliente efetivamente gastou — incluí-lo
infla o "total gasto" reportado.

**Correção:** filtrar `status = 'paid'` (ajustável conforme a regra
de negócio exata — por exemplo, incluir `refunded` separadamente como
métrica própria, se for útil para o time financeiro, mas não misturado
no mesmo total).

**Prova:** no dataset de teste, um pedido `cancelled` de R$30 do
cliente "Bruno" entra na soma da query original.

### 🟡 Baixo — `GROUP BY c.name` em vez de `GROUP BY c.id, c.name`
Se dois clientes diferentes tiverem o mesmo nome (situação comum e
não impedida pelo schema), a query original os agrupa como se fossem
UM cliente só, somando os gastos dos dois. Além disso, alguns bancos
(Postgres, por padrão) nem aceitam `GROUP BY` de uma coluna não-chave
sem agrupar também pela chave primária correspondente — a query
falharia com erro de sintaxe nesses bancos.

### 🟡 Baixo — Performance: função aplicada à coluna impede uso de índice
`MONTH(o.created_at) = ...` aplica uma função sobre a coluna
`created_at` em toda linha da tabela `orders` antes de comparar —
isso é "não-sargable": o banco não consegue usar um índice em
`created_at` para essa condição, forçando uma varredura completa
(full table scan) mesmo que exista índice. Comparações por intervalo
de data (`created_at >= X AND created_at < Y`), como na versão
corrigida, permitem que o otimizador use o índice normalmente.

---

## Boas práticas aplicadas na correção (`fixed.sql`)

- `LEFT JOIN` explícito em vez de junção implícita por vírgula —
  mais claro e correto para o requisito de incluir clientes sem
  pedidos.
- Filtro de data como intervalo (`>= início do mês`, `< início do
  próximo mês`) — correto (considera ano) e sargable (usa índice).
- Filtro de `status = 'paid'` movido para a cláusula `ON` do `LEFT
  JOIN` (não para o `WHERE`) — importante: colocar esse filtro no
  `WHERE` transformaria o `LEFT JOIN` de volta em algo equivalente a
  um `INNER JOIN`, reintroduzindo o primeiro bug.
- `GROUP BY c.id, c.name` — agrupa pela chave primária real, evitando
  colisão de nomes duplicados.
- `COALESCE(SUM(...), 0)` — clientes sem pedidos mostram `0` em vez
  de `NULL`, mais amigável para quem consome o relatório.

## Nota geral

| Critério | Original | Corrigido |
|---|---|---|
| Atende ao requisito do prompt (clientes sem pedidos) | ❌ | ✅ |
| Filtra corretamente por mês/ano | ❌ | ✅ |
| Soma apenas pedidos pagos | ❌ | ✅ |
| Robusto a nomes duplicados | ❌ | ✅ |
| Sargable / uso de índice | ❌ | ✅ |

**Recomendação:** para relatórios financeiros/de negócio, sempre
validar a query gerada por IA com um **dataset de teste desenhado
para pegar esses casos de borda** (cliente sem pedidos, pedido
cancelado, pedido do mesmo mês em ano diferente) — como feito em
`demo_report.py`. É exatamente esse tipo de bug "silencioso" (a query
roda, retorna dados, e parece plausível) que passa despercebido em
review superficial e só aparece quando alguém nota que os números do
relatório não batem.
