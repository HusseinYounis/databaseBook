import sqlite3
import threading
import time

DB = 'examples/transactions.db'

# Prepare database
con = sqlite3.connect(DB)
cur = con.cursor()
cur.executescript(open('examples/transactions_example.sql').read())
con.commit()
con.close()

# Helper to print balances with retry
import sys

def print_balances(label, retries=5, delay=0.2):
    for i in range(retries):
        try:
            c = sqlite3.connect(DB, timeout=10)
            rows = c.execute('SELECT id, owner, balance FROM accounts ORDER BY id').fetchall()
            print(label, rows)
            c.close()
            return
        except sqlite3.OperationalError as e:
            if i < retries-1:
                time.sleep(delay)
                continue
            print('Failed to read balances:', e, file=sys.stderr)
            return

# Scenario: lost update
def worker1():
    try:
        c = sqlite3.connect(DB, isolation_level=None)
        print('W1: BEGIN')
        c.execute('BEGIN')
        bal = c.execute("SELECT balance FROM accounts WHERE id = 1").fetchone()[0]
        print('W1 read balance:', bal)
        new = bal - 30
        time.sleep(1.5)  # allow worker2 to update
        print('W1 writing new balance:', new)
        c.execute('UPDATE accounts SET balance = ? WHERE id = 1', (new,))
        c.execute('COMMIT')
    except sqlite3.OperationalError as e:
        print('W1 error:', e)
    finally:
        try:
            c.close()
        except Exception:
            pass


def worker2():
    try:
        c = sqlite3.connect(DB, isolation_level=None)
        print('W2: BEGIN')
        c.execute('BEGIN')
        bal = c.execute("SELECT balance FROM accounts WHERE id = 1").fetchone()[0]
        print('W2 read balance:', bal)
        new = bal - 20
        print('W2 writing new balance:', new)
        c.execute('UPDATE accounts SET balance = ? WHERE id = 1', (new,))
        c.execute('COMMIT')
    except sqlite3.OperationalError as e:
        print('W2 error:', e)
    finally:
        try:
            c.close()
        except Exception:
            pass

print('Initial balances:')
print_balances('initial')

# Run workers concurrently
t1 = threading.Thread(target=worker1)
t2 = threading.Thread(target=worker2)

t1.start()
# small delay to ensure interleaving (worker2 reads after worker1)
time.sleep(0.5)
t2.start()

t1.join()
t2.join()

print('Balances after concurrent updates (lost update demonstration):')
print_balances('after lost update')

# Reset DB for safe transfer example
con = sqlite3.connect(DB)
con.execute('UPDATE accounts SET balance = ? WHERE id = 1', (100.0,))
con.execute('UPDATE accounts SET balance = ? WHERE id = 2', (50.0,))
con.commit()
con.close()

# Correct approach: use explicit locking (BEGIN IMMEDIATE) or proper transactions
def safe_transfer():
    c = sqlite3.connect(DB, isolation_level=None)
    try:
        print('Safe transfer: BEGIN IMMEDIATE')
        c.execute('BEGIN IMMEDIATE')  # acquire write lock
        bal1 = c.execute('SELECT balance FROM accounts WHERE id = 1').fetchone()[0]
        bal2 = c.execute('SELECT balance FROM accounts WHERE id = 2').fetchone()[0]
        print('Balances inside safe transfer, before:', bal1, bal2)
        c.execute('UPDATE accounts SET balance = balance - 40 WHERE id = 1')
        c.execute('UPDATE accounts SET balance = balance + 40 WHERE id = 2')
        c.execute('COMMIT')
    except Exception as e:
        print('Safe transfer error:', e)
        c.execute('ROLLBACK')
    finally:
        c.close()

safe_transfer()
print('Balances after safe transfer:')
print_balances('after safe transfer')
