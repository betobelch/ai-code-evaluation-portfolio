# Rubrica de Avaliação de Código Gerado por IA

🇧🇷 Português · [🇺🇸 English](scoring-rubric.en.md)

Rubrica usada para pontuar cada exemplo deste portfólio (0–10),
pensada especificamente para os padrões de erro mais comuns em código
gerado por assistentes de IA.

## Critérios (peso relativo entre parênteses)

1. **Corretude funcional (peso 3)** — o código faz o que foi pedido,
   em todos os casos, não só no caminho feliz? Bugs de lógica sutil
   (off-by-one, condição de corrida, comparação de tipo errada) entram
   aqui.

2. **Robustez a entrada inválida/inesperada (peso 2)** — o código
   lança exceções não tratadas, ou trata graciosamente campos
   ausentes, tipos errados, valores nulos, listas/dicts vazios?
   Código gerado por IA tende a assumir "caminho feliz" com mais
   frequência do que código escrito por humanos experientes, porque o
   modelo tende a otimizar para o exemplo mais provável do prompt, não
   para os casos de borda.

3. **Segurança (peso 2)** — existe superfície de ataque óbvia
   (injeção de SQL/comando, XSS, desserialização insegura, segredos
   hardcoded, validação insuficiente em fronteira de confiança)?

4. **Performance/escalabilidade (peso 1)** — o código tem
   complexidade razoável para o volume de dados esperado (evita
   N+1, funções não-sargable em queries, cópias desnecessárias,
   estruturas de dados inadequadas)?

5. **Boas práticas / manutenibilidade (peso 1)** — nomes claros,
   preservação de metadados (`functools.wraps` etc.), ausência de
   anti-padrões conhecidos (argumento default mutável, "magic
   numbers", etc.), tratamento de erro específico em vez de genérico.

6. **Aderência ao que foi pedido (peso 1)** — quando o prompt tem um
   requisito explícito (ex.: "incluindo clientes que ainda não
   compraram nada"), o código atende literalmente a esse requisito,
   ou ele foi silenciosamente ignorado/mal interpretado?

## Como usar

Para cada critério, pontuar 0 (falha total), 1 (parcial/falha em
casos de borda) ou 2 (atende bem), multiplicar pelo peso, somar, e
normalizar para 0–10. Isso é uma ferramenta de calibração para
comparação entre exemplos deste portfólio — não uma fórmula rígida.

## Padrões de bug recorrentes observados nos 4 exemplos

Um padrão interessante ao avaliar os 4 exemplos deste portfólio:
nenhum bug encontrado é um erro de sintaxe ou algo que um linter
pegaria — todo código roda sem erro no caminho feliz. Os bugs reais
estão em:

- **Assumir que a entrada será sempre bem-comportada** (exemplo 4 —
  validação que crasha com o que deveria validar).
- **Padrões de concorrência/assincronia mal aplicados** (exemplos 1 e
  2 — cache sem lock, `forEach` com callback `async` não esperado).
- **Requisitos explícitos do prompt sendo parcialmente ignorados**
  pela implementação (exemplo 3 — "incluindo clientes sem compras"
  não implementado apesar de estar no pedido).
- **Casos de borda temporais/estado** (exemplo 3 — comparação de mês
  sem considerar o ano).

Esse é o padrão mais importante para quem faz code review de código
gerado por IA: o código quase sempre "parece certo" e roda sem erro
no teste manual óbvio — os bugs aparecem em volume, concorrência,
entrada malformada, ou casos de borda temporais, que exigem teste
deliberado para descobrir (por isso todo exemplo deste portfólio vem
com um script de demonstração executável, não só a explicação em
texto).
