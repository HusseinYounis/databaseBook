"""
PostgreSQL transaction anomaly demos: non-repeatable read and phantom read.
Requires psycopg2 and access to a PostgreSQL server.
Configure via environment variables: PGHOST, PGPORT, PGUSER, PGPASSWORD, PGDATABASE

Run: python examples/transactions_demo_pg.py
"""
import os
import time
import threading
import psycopg2
from psycopg2 import sql

DSN = {
    'host': os.environ.get('PGHOST', 'localhost'),
    'port': os.environ.get('PGPORT', '5432'),
    'user': os.environ.get('PGUSER', 'postgres'),
    'password': os.environ.get('PGPASSWORD', ''),
    'dbname': os.environ.get('PGDATABASE', 'postgres')
}

def conn():
    return psycopg2.connect(**DSN)

def setup():
    with conn() as c:
        with c.cursor() as cur:
            cur.execute("DROP TABLE IF EXISTS products;")
            cur.execute("CREATE TABLE products (id SERIAL PRIMARY KEY, name TEXT, price NUMERIC);")
            cur.execute("INSERT INTO products (name, price) VALUES ('Widget', 10.0), ('Gadget', 20.0);")
    print('Setup complete')

# Non-repeatable read demo
def non_repeatable_read_demo():
    print('\n--- Non-repeatable read demo (READ COMMITTED) ---')
    # Transaction A: read price twice
    def txn_a():
        con = conn()
        con.set_session(isolation_level='READ COMMITTED', autocommit=False)
        cur = con.cursor()
        cur.execute("SELECT price FROM products WHERE id=1;")
        p1 = cur.fetchone()[0]
        print('A read price first:', p1)
        time.sleep(2)
        cur.execute("SELECT price FROM products WHERE id=1;")
        p2 = cur.fetchone()[0]
        print('A read price second:', p2)
        con.commit()
        cur.close(); con.close()

    # Transaction B: update and commit
    def txn_b():
        time.sleep(0.5)
        con = conn()
        con.set_session(isolation_level='READ COMMITTED', autocommit=False)
        cur = con.cursor()
        cur.execute("UPDATE products SET price = price + 5 WHERE id=1;")
        con.commit()
        print('B updated price and committed')
        cur.close(); con.close()

    a = threading.Thread(target=txn_a)
    b = threading.Thread(target=txn_b)
    a.start(); b.start(); a.join(); b.join()

    print('Non-repeatable read demo done. Under READ COMMITTED, A sees updated value on second read.')

# Phantom read demo
def phantom_read_demo():
    print('\n--- Phantom read demo (READ COMMITTED vs REPEATABLE READ) ---')
    # Transaction A: count rows twice
    def txn_a(isolation):
        con = conn()
        con.set_session(isolation_level=isolation, autocommit=False)
        cur = con.cursor()
        cur.execute("SELECT COUNT(*) FROM products WHERE price > 0;")
        c1 = cur.fetchone()[0]
        print(f'A({isolation}) count first:', c1)
        time.sleep(2)
        cur.execute("SELECT COUNT(*) FROM products WHERE price > 0;")
        c2 = cur.fetchone()[0]
        print(f'A({isolation}) count second:', c2)
        con.commit()
        cur.close(); con.close()

    def txn_b():
        time.sleep(0.5)
        con = conn()
        cur = con.cursor()
        cur.execute("INSERT INTO products (name,price) VALUES ('NewProd', 5.0);")
        con.commit()
        print('B inserted a new product and committed')
        cur.close(); con.close()

    # Run under READ COMMITTED
    a1 = threading.Thread(target=txn_a, args=('READ COMMITTED',))
    b1 = threading.Thread(target=txn_b)
    a1.start(); b1.start(); a1.join(); b1.join()

    # Run under REPEATABLE READ
    a2 = threading.Thread(target=txn_a, args=('REPEATABLE READ',))
    b2 = threading.Thread(target=txn_b)
    a2.start(); b2.start(); a2.join(); b2.join()

    print('Phantom demo done. Under READ COMMITTED, A sees phantom row; under REPEATABLE READ, snapshot prevents it (Postgres).')

if __name__ == '__main__':
    try:
        import psycopg2
    except ImportError:
        print('psycopg2 is required to run this demo. Install with `pip install psycopg2-binary`.')
        raise
    setup()
    non_repeatable_read_demo()
    phantom_read_demo()
