"""Simple test harness to validate required library queries against examples/library.db.
Run: python -m pytest tests/run_library_tests.py  OR python tests/run_library_tests.py
"""
import sqlite3
import os

DB = os.path.join('examples', 'library.db')

EXPECTED = {
    'overdue_loans': [
        # loan_id, borrower_name
        # we don't hardcode exact values; instead test the query runs and returns expected columns
    ]
}

# Example tests: ensure the required queries produce results with expected columns

def run_query(q):
    con = sqlite3.connect(DB)
    cur = con.cursor()
    cur.execute(q)
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    con.close()
    return cols, rows


def test_authors_available_copies():
    q = """
    SELECT a.name, COALESCE(SUM(CASE WHEN c.status='available' THEN 1 ELSE 0 END),0) AS available_copies
    FROM authors a
    LEFT JOIN book_authors ba ON a.id = ba.author_id
    LEFT JOIN copies c ON ba.isbn = c.isbn
    GROUP BY a.id, a.name
    ORDER BY available_copies DESC;
    """
    cols, rows = run_query(q)
    assert 'name' in cols
    assert 'available_copies' in cols
    # sample expectation: at least one row
    assert len(rows) >= 1


if __name__ == '__main__':
    print('Running library tests...')
    test_authors_available_copies()
    print('All tests passed (basic checks).')
