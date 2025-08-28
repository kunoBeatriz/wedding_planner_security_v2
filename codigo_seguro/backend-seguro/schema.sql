PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS guests;
DROP TABLE IF EXISTS gifts;

CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL CHECK(length(username) >= 3),
    password TEXT NOT NULL
);

CREATE TABLE guests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    table_number INTEGER NOT NULL CHECK(table_number >= 0),
    side TEXT CHECK(side IN ('novio','novia','otro')),
    obsequio TEXT
);

CREATE TABLE gifts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cerveza TEXT,
    dinero REAL CHECK(dinero >= 0),
    presente TEXT,
    id_guest INTEGER NOT NULL,
    FOREIGN KEY(id_guest) REFERENCES guests(id) ON DELETE CASCADE
);
