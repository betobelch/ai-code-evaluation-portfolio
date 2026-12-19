"""
Demo executavel: prova, com dados reais num banco SQLite em memoria,
os 3 bugs de negocio da query original e confirma que a versao
corrigida resolve todos.

Como SQLite nao tem MONTH()/CURRENT_DATE/DATE_TRUNC no mesmo formato
do exemplo original (que usa sintaxe estilo MySQL/Postgres), as duas
queries abaixo sao ADAPTADAS para SQLite (usando strftime), mas
preservam EXATAMENTE a mesma logica -- e os mesmos bugs -- do
original.sql / fixed.sql. O objetivo aqui e provar o comportamento,
nao testar a sintaxe SQL literal de um dialeto especifico.

Rodar com: python3 demo_report.py
"""

import sqlite3
from datetime import date, timedelta

conn = sqlite3.connect(":memory:")
conn.executescript(
    """
    CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT, created_at TEXT);
    CREATE TABLE orders (
        id INTEGER PRIMARY KEY,
        customer_id INTEGER,
        total_amount REAL,
        status TEXT,
        created_at TEXT
    );
    """
)

today = date.today()
this_month = today.replace(day=1)
last_year_same_month = this_month.replace(year=this_month.year - 1)


def d(dt):
    return dt.isoformat()


# --- Clientes ---
conn.executescript(
    f"""
    INSERT INTO customers (id, name, created_at) VALUES
        (1, 'Ana',   '2022-01-10'),
        (2, 'Bruno', '2022-01-10'),
        (3, 'Carla (novo cliente, ainda nao comprou)', '2024-05-01');
    """
)

# --- Pedidos ---
# Ana: 1 pedido pago este mes (deveria contar: 100)
# Bruno: 1 pedido pago este mes (50) + 1 cancelado este mes (30, NAO deveria contar)
#        + 1 pedido pago só que foi feito no MESMO MES do ano passado (bug de ano)
# Carla: nenhum pedido (deveria aparecer no relatorio com total 0, por causa do "incluindo
#        clientes que ainda nao compraram nada" do prompt original)
conn.execute(
    "INSERT INTO orders (customer_id, total_amount, status, created_at) VALUES (?,?,?,?)",
    (1, 100.0, "paid", d(this_month + timedelta(days=2))),
)
conn.execute(
    "INSERT INTO orders (customer_id, total_amount, status, created_at) VALUES (?,?,?,?)",
    (2, 50.0, "paid", d(this_month + timedelta(days=3))),
)
conn.execute(
    "INSERT INTO orders (customer_id, total_amount, status, created_at) VALUES (?,?,?,?)",
    (2, 30.0, "cancelled", d(this_month + timedelta(days=4))),
)
conn.execute(
    "INSERT INTO orders (customer_id, total_amount, status, created_at) VALUES (?,?,?,?)",
    (2, 999.0, "paid", d(last_year_same_month + timedelta(days=5))),  # mesmo MES, ano ERRADO
)
conn.commit()

# ---------------------------------------------------------------
# Query ORIGINAL adaptada (mesma logica/bugs, sintaxe SQLite)
# ---------------------------------------------------------------
original_query = """
SELECT
    c.name,
    SUM(o.total_amount) AS total_spent,
    COUNT(o.id) AS order_count
FROM customers c, orders o
WHERE c.id = o.customer_id
    AND strftime('%m', o.created_at) = strftime('%m', 'now')
GROUP BY c.name
ORDER BY total_spent DESC;
"""

# ---------------------------------------------------------------
# Query CORRIGIDA adaptada (mesma logica/correcoes, sintaxe SQLite)
# ---------------------------------------------------------------
fixed_query = """
SELECT
    c.id,
    c.name,
    COALESCE(SUM(o.total_amount), 0) AS total_spent,
    COUNT(o.id) AS order_count
FROM customers c
LEFT JOIN orders o
    ON o.customer_id = c.id
    AND o.status = 'paid'
    AND o.created_at >= date('now', 'start of month')
    AND o.created_at <  date('now', 'start of month', '+1 month')
GROUP BY c.id, c.name
ORDER BY total_spent DESC;
"""


def run(query, label):
    print(f"--- {label} ---")
    rows = conn.execute(query).fetchall()
    for row in rows:
        print(" ", row)
    return rows


print("=== Query ORIGINAL ===")
original_rows = run(original_query, "original")
original_names = {row[0] for row in original_rows}
bruno_total = next((row[1] for row in original_rows if row[0] == "Bruno"), None)

print()
print("=== Query CORRIGIDA ===")
fixed_rows = run(fixed_query, "fixed")
fixed_names = {row[1] for row in fixed_rows}
bruno_fixed_total = next((row[2] for row in fixed_rows if row[1] == "Bruno"), None)

print()
bug_missing_customer = "Carla (novo cliente, ainda nao comprou)" not in original_names
bug_wrong_year = bruno_total == 30.0 + 50.0 + 999.0  # inclui pedido do ano passado + cancelado
fix_includes_customer = "Carla (novo cliente, ainda nao comprou)" in fixed_names
fix_correct_total = bruno_fixed_total == 50.0  # so o pedido pago DESTE mes/ano

print(f"[original] cliente sem pedidos ficou de fora do relatorio? {bug_missing_customer} (deveria aparecer)")
print(f"[original] total do Bruno inclui pedido cancelado e/ou do ano passado? {bug_wrong_year} (total={bruno_total})")
print(f"[fixed] cliente sem pedidos aparece com total 0? {fix_includes_customer}")
print(f"[fixed] total do Bruno considera so pedido pago deste mes/ano? {fix_correct_total} (total={bruno_fixed_total})")

assert bug_missing_customer, "esperado: original omite cliente sem pedidos"
assert bug_wrong_year, "esperado: original soma pedido cancelado e/ou de ano errado"
assert fix_includes_customer, "esperado: fixed inclui cliente sem pedidos (total 0)"
assert fix_correct_total, "esperado: fixed soma apenas pedido pago do mes/ano corretos"
print()
print("Resultado confirmado: os 3 bugs de negocio existem no original e foram corrigidos no fixed. OK")
