-- transactions_example.sql
-- Schema and seed for transactions lab
PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS accounts;

CREATE TABLE accounts (
  id INTEGER PRIMARY KEY,
  owner TEXT NOT NULL,
  balance NUMERIC NOT NULL
);

INSERT INTO accounts (id, owner, balance) VALUES
  (1, 'Alice', 100.00),
  (2, 'Bob', 50.00);

-- Simple transfer function (example):
-- UPDATE accounts SET balance = balance - 10 WHERE id = 1;
-- UPDATE accounts SET balance = balance + 10 WHERE id = 2;
