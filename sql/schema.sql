PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS departments (
    id INTEGER NOT NULL PRIMARY KEY CHECK (id > 0),
    event_date TEXT NOT NULL,
    category TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS members (
    id INTEGER NOT NULL PRIMARY KEY CHECK (id > 0),
    event_date TEXT NOT NULL,
    category TEXT NOT NULL,
    department_id INTEGER NOT NULL REFERENCES departments(id)
);
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER NOT NULL PRIMARY KEY CHECK (id > 0),
    event_date TEXT NOT NULL,
    category TEXT NOT NULL,
    department_id INTEGER NOT NULL REFERENCES departments(id),
    member_id INTEGER NOT NULL REFERENCES members(id)
);
CREATE TABLE IF NOT EXISTS finance (
    id INTEGER NOT NULL PRIMARY KEY CHECK (id > 0),
    event_date TEXT NOT NULL,
    category TEXT NOT NULL,
    department_id INTEGER NOT NULL REFERENCES departments(id),
    amount_pence INTEGER NOT NULL CHECK (amount_pence >= 0)
);
CREATE TABLE IF NOT EXISTS visitors (
    id INTEGER NOT NULL PRIMARY KEY CHECK (id > 0),
    event_date TEXT NOT NULL,
    category TEXT NOT NULL,
    department_id INTEGER NOT NULL REFERENCES departments(id)
);
CREATE TABLE IF NOT EXISTS workers (
    id INTEGER NOT NULL PRIMARY KEY CHECK (id > 0),
    event_date TEXT NOT NULL,
    category TEXT NOT NULL,
    department_id INTEGER NOT NULL REFERENCES departments(id),
    member_id INTEGER NOT NULL REFERENCES members(id)
);
CREATE TABLE IF NOT EXISTS digital (
    id INTEGER NOT NULL PRIMARY KEY CHECK (id > 0),
    event_date TEXT NOT NULL,
    category TEXT NOT NULL,
    department_id INTEGER NOT NULL REFERENCES departments(id),
    views INTEGER NOT NULL CHECK (views >= 0)
);
CREATE TABLE IF NOT EXISTS registrations (
    id INTEGER NOT NULL PRIMARY KEY CHECK (id > 0),
    event_date TEXT NOT NULL,
    category TEXT NOT NULL,
    department_id INTEGER NOT NULL REFERENCES departments(id),
    member_id INTEGER NOT NULL REFERENCES members(id)
);
CREATE TABLE IF NOT EXISTS assets (
    id INTEGER NOT NULL PRIMARY KEY CHECK (id > 0),
    event_date TEXT NOT NULL,
    category TEXT NOT NULL,
    department_id INTEGER NOT NULL REFERENCES departments(id),
    cost_pence INTEGER NOT NULL CHECK (cost_pence >= 0)
);
