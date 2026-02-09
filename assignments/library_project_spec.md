# Library Project — Specification

Objective: Implement a small library database, implement features, and write a short report presenting design decisions.

Requirements:

1. Create a normalized schema supporting books, authors, copies, borrowers, and loans.
2. Implement the schema in SQLite and seed with sample data (≥ 20 books, ≥ 50 copies, ≥ 10 borrowers).
3. Implement queries:
   - List overdue loans (relative to a given date)
   - Top 5 authors by available copies
   - Monthly loan statistics (number of loans per month)
4. Prepare a short report (1-2 pages) describing schema, FDs, candidate keys, and why design is in 3NF.
5. Include an optional extension (e.g., reservation system, fines calculation, or analytics dashboard).

Deliverables:
- `schema.sql` and `seed_data.sql`
- `queries.sql` with required queries
- `report.pdf` or `report.md`

Automated testing:
- Use `tests/run_library_tests.py` to validate basic query outputs against `examples/library.db`.
- To run tests locally: `python -m pytest tests/run_library_tests.py` or `python tests/run_library_tests.py` for a quick check.

Grading rubric: see `library_project_rubric.md`.