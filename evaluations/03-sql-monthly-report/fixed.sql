-- Versão corrigida da query de relatório mensal, com as correções
-- detalhadas em evaluation.md.

SELECT
    c.id,
    c.name,
    COALESCE(SUM(o.total_amount), 0) AS total_spent,
    COUNT(o.id) AS order_count
FROM customers c
LEFT JOIN orders o
    ON o.customer_id = c.id
    AND o.status = 'paid'
    AND o.created_at >= DATE_TRUNC('month', CURRENT_DATE)
    AND o.created_at <  DATE_TRUNC('month', CURRENT_DATE) + INTERVAL '1 month'
GROUP BY c.id, c.name
ORDER BY total_spent DESC;
