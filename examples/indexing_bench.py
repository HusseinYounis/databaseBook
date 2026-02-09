"""Microbenchmark for indexing experiments on examples/library.db

Usage:
  python examples/indexing_bench.py [--csv OUT.csv] [--json OUT.json] [--plot OUT.png]

This script runs several queries multiple times, reports median timing, then creates indexes and repeats. It can save results to CSV/JSON and produce a simple bar plot.
"""
import sqlite3
import time
import statistics
import argparse
import csv
import json
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

DB = 'examples/library.db'

QUERIES = {
    'copies_per_book': ("SELECT b.title, COUNT(c.copy_id) AS copies FROM books b LEFT JOIN copies c ON b.isbn = c.isbn GROUP BY b.isbn;", []),
    'authors_available': ("SELECT a.name, COALESCE(SUM(CASE WHEN c.status='available' THEN 1 ELSE 0 END),0) AS available_copies FROM authors a LEFT JOIN book_authors ba ON a.id = ba.author_id LEFT JOIN copies c ON ba.isbn = c.isbn GROUP BY a.id, a.name;", []),
    'active_loans': ("SELECT l.loan_id, c.copy_id, b.title, bor.name FROM loans l JOIN copies c ON l.copy_id = c.copy_id JOIN books b ON c.isbn = b.isbn JOIN borrowers bor ON l.borrower_id = bor.id WHERE l.return_date IS NULL;", []),
}

REPEATS = 8
WARMUP = 2


def run_query(cur, sql):
    cur.execute(sql)
    return cur.fetchall()


def time_query(cur, sql):
    # warmup
    for _ in range(WARMUP):
        run_query(cur, sql)
    times = []
    for _ in range(REPEATS):
        t0 = time.perf_counter()
        run_query(cur, sql)
        t1 = time.perf_counter()
        times.append(t1-t0)
    return statistics.median(times), times


def run_bench(conn):
    cur = conn.cursor()
    results = {}
    for k, (q, _) in QUERIES.items():
        med, times = time_query(cur, q)
        results[k] = {'median': med, 'times': times}
    return results


def save_results_csv(path, base, indexed):
    keys = sorted(base.keys())
    with open(path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['query', 'baseline_median_s', 'indexed_median_s', 'percent_change'])
        for k in keys:
            before = base[k]['median']
            after = indexed[k]['median']
            change = ((before - after) / before * 100) if before > 0 else 0.0
            writer.writerow([k, f'{before:.6f}', f'{after:.6f}', f'{change:.2f}'])


def save_results_json(path, base, indexed):
    out = {}
    for k in sorted(base.keys()):
        out[k] = {
            'baseline_median_s': base[k]['median'],
            'baseline_times_s': base[k]['times'],
            'indexed_median_s': indexed[k]['median'],
            'indexed_times_s': indexed[k]['times'],
            'percent_change': ((base[k]['median'] - indexed[k]['median']) / base[k]['median'] * 100) if base[k]['median']>0 else 0.0
        }
    with open(path, 'w') as f:
        json.dump(out, f, indent=2)


def plot_results(path, base, indexed):
    keys = sorted(base.keys())
    baseline = [base[k]['median'] for k in keys]
    after = [indexed[k]['median'] for k in keys]
    x = range(len(keys))

    fig, ax = plt.subplots(figsize=(8,4))
    ax.bar([i-0.15 for i in x], baseline, width=0.3, label='baseline')
    ax.bar([i+0.15 for i in x], after, width=0.3, label='indexed')
    ax.set_xticks(x)
    ax.set_xticklabels(keys, rotation=20, ha='right')
    ax.set_ylabel('Median time (s)')
    ax.set_title('Benchmark: median query times before/after index')
    ax.legend()
    plt.tight_layout()
    fig.savefig(path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--csv', help='Write results CSV')
    parser.add_argument('--json', help='Write results JSON')
    parser.add_argument('--plot', help='Write plot PNG')
    args = parser.parse_args()

    # baseline
    conn = sqlite3.connect(DB)
    print('Running baseline benchmarks...')
    base = run_bench(conn)
    for k, v in base.items():
        print(f'{k}: median={v["median"]:.6f}s')

    # create indexes
    print('\nCreating indexes: ix_copies_isbn, ix_book_authors_author')
    conn.execute('CREATE INDEX IF NOT EXISTS ix_copies_isbn ON copies(isbn);')
    conn.execute('CREATE INDEX IF NOT EXISTS ix_book_authors_author ON book_authors(author_id);')
    conn.commit()

    print('Running indexed benchmarks...')
    indexed = run_bench(conn)
    for k, v in indexed.items():
        print(f'{k}: median={v["median"]:.6f}s')

    # show improvements
    print('\nImprovements (percentage change in median):')
    for k in base:
        before = base[k]['median']
        after = indexed[k]['median']
        change = ((before - after) / before * 100) if before > 0 else 0.0
        print(f'{k}: {change:.2f}% faster')

    # optional outputs
    if args.csv:
        save_results_csv(args.csv, base, indexed)
        print('Saved CSV to', args.csv)
    if args.json:
        save_results_json(args.json, base, indexed)
        print('Saved JSON to', args.json)
    if args.plot:
        plot_results(args.plot, base, indexed)
        print('Saved plot to', args.plot)

    conn.close()

if __name__ == '__main__':
    main()
