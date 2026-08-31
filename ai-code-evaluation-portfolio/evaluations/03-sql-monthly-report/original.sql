-- Código gerado por IA (prompt do usuário: "escreva uma query SQL que
-- mostra o total gasto por cada cliente no mês atual, incluindo
-- clientes que ainda não compraram nada").
--
-- Este é o código EXATAMENTE como a IA gerou -- sem alteracoes -- para
-- fins de avaliacao.
--
-- Schema assumido:
--   customers(id, name, created_at)
--   orders(id, customer_id, total_amount, status, created_at)
--     status: 'pending' | 'paid' | 'refunded' | 'cancelled'

SELECT
    c.name,
    SUM(o.total_amount) AS total_spent,
    COUNT(o.id) AS order_count
FROM customers c, orders o
WHERE c.id = o.customer_id
    AND MONTH(o.created_at) = MONTH(CURRENT_DATE)
GROUP BY c.name
ORDER BY total_spent DESC;
