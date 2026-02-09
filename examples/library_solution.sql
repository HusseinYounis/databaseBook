-- Solutions / example queries (library_solution.sql)

-- 1. List all books with their authors
SELECT b.title, group_concat(a.name, ', ') AS authors
FROM books b
LEFT JOIN book_authors ba ON b.isbn = ba.isbn
LEFT JOIN authors a ON ba.author_id = a.id
GROUP BY b.isbn, b.title;

-- 2. Find currently loaned copies (active loans)
SELECT l.loan_id, c.copy_id, b.title, bor.name, l.loan_date, l.due_date
FROM loans l
JOIN copies c ON l.copy_id = c.copy_id
JOIN books b ON c.isbn = b.isbn
JOIN borrowers bor ON l.borrower_id = bor.id
WHERE l.return_date IS NULL;

-- 3. Count copies per book
SELECT b.title, COUNT(c.copy_id) AS copies
FROM books b
LEFT JOIN copies c ON b.isbn = c.isbn
GROUP BY b.isbn;

-- 4. Overdue loans relative to an example date (2026-02-06)
SELECT l.loan_id, bor.name, b.title, l.due_date
FROM loans l
JOIN borrowers bor ON l.borrower_id = bor.id
JOIN copies c ON l.copy_id = c.copy_id
JOIN books b ON c.isbn = b.isbn
WHERE l.return_date IS NULL
  AND date(l.due_date) < date('2026-02-06');
