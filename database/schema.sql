-- AI Requirements Engineering System (SQLite Schema)

CREATE TABLE IF NOT EXISTS requirements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    type TEXT NOT NULL,
    priority TEXT NOT NULL,
    module TEXT,
    actor TEXT,
    status TEXT DEFAULT 'Pending',
    formalization TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS chat_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_message TEXT NOT NULL,
    ai_response TEXT NOT NULL,
    requirement_id INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (requirement_id) REFERENCES requirements(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    role TEXT DEFAULT 'developer',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_priority ON requirements(priority);
CREATE INDEX IF NOT EXISTS idx_type ON requirements(type);
CREATE INDEX IF NOT EXISTS idx_status ON requirements(status);

INSERT OR IGNORE INTO requirements (id, title, description, type, priority, module, actor, status) VALUES
(1, 'Sample Login Feature', 'Implement user login with email and password', 'Feature', 'P1', 'Authentication', 'User', 'Approved'),
(2, 'Fix Payment Bug', 'Payment fails on checkout button click', 'Bug', 'P0', 'Payment', 'User', 'Pending');
