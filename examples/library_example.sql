-- Library schema and seed data (library_example.sql)
-- Run: sqlite3 library.db < library_example.sql

PRAGMA foreign_keys = ON;

-- Drop tables if exist (for re-run convenience)
DROP TABLE IF EXISTS loans;
DROP TABLE IF EXISTS copies;
DROP TABLE IF EXISTS book_authors;
DROP TABLE IF EXISTS authors;
DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS borrowers;

-- Books
CREATE TABLE books (
  isbn TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  publisher TEXT
);

-- Authors
CREATE TABLE authors (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL
);

-- Associative table for M:N (books-authors)
CREATE TABLE book_authors (
  isbn TEXT NOT NULL,
  author_id INTEGER NOT NULL,
  PRIMARY KEY (isbn, author_id),
  FOREIGN KEY (isbn) REFERENCES books(isbn),
  FOREIGN KEY (author_id) REFERENCES authors(id)
);

-- Copies (physical copies of books)
CREATE TABLE copies (
  copy_id INTEGER PRIMARY KEY AUTOINCREMENT,
  isbn TEXT NOT NULL,
  status TEXT CHECK(status IN ('available','on_loan','lost')) DEFAULT 'available',
  FOREIGN KEY (isbn) REFERENCES books(isbn)
);

-- Borrowers
CREATE TABLE borrowers (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  email TEXT UNIQUE
);

-- Loans
CREATE TABLE loans (
  loan_id INTEGER PRIMARY KEY AUTOINCREMENT,
  copy_id INTEGER NOT NULL,
  borrower_id INTEGER NOT NULL,
  loan_date TEXT NOT NULL, -- ISO date YYYY-MM-DD
  due_date TEXT NOT NULL,
  return_date TEXT,
  FOREIGN KEY (copy_id) REFERENCES copies(copy_id),
  FOREIGN KEY (borrower_id) REFERENCES borrowers(id)
);

-- Seed data
INSERT INTO books (isbn, title, publisher) VALUES
  ('978-0-123456-47-2', 'Introduction to Databases', 'Uni Press'),
  ('978-1-234567-89-7', 'Advanced SQL', 'Tech Books'),
  ('978-0-999999-00-1', 'Data Modeling Essentials', 'Academic Pub');

INSERT INTO authors (name) VALUES
  ('C. J. Date'),
  ('S. Navathe'),
  ('A. Author');

INSERT INTO book_authors (isbn, author_id) VALUES
  ('978-0-123456-47-2', 1),
  ('978-1-234567-89-7', 2),
  ('978-0-999999-00-1', 2),
  ('978-0-999999-00-1', 3);

-- Create copies
INSERT INTO copies (isbn, status) VALUES
  ('978-0-123456-47-2', 'available'),
  ('978-0-123456-47-2', 'available'),
  ('978-1-234567-89-7', 'available'),
  ('978-0-999999-00-1', 'available');

-- Borrowers
INSERT INTO borrowers (name, email) VALUES
  ('Alice', 'alice@example.com'),
  ('Bob', 'bob@example.com');

-- Loans (one active loan)
INSERT INTO loans (copy_id, borrower_id, loan_date, due_date, return_date) VALUES
  (1, 1, '2026-01-20', '2026-02-03', NULL),
  (3, 2, '2026-01-25', '2026-02-08', '2026-01-30');

-- Sample queries
-- List all books with their authors
SELECT b.title, group_concat(a.name, ', ') AS authors
FROM books b
LEFT JOIN book_authors ba ON b.isbn = ba.isbn
LEFT JOIN authors a ON ba.author_id = a.id
GROUP BY b.isbn, b.title;

-- Find currently loaned copies
SELECT l.loan_id, c.copy_id, b.title, bor.name, l.loan_date, l.due_date
FROM loans l
JOIN copies c ON l.copy_id = c.copy_id
JOIN books b ON c.isbn = b.isbn
JOIN borrowers bor ON l.borrower_id = bor.id
WHERE l.return_date IS NULL;

-- Count copies per book
SELECT b.title, COUNT(c.copy_id) AS copies
FROM books b
LEFT JOIN copies c ON b.isbn = c.isbn
GROUP BY b.isbn;
