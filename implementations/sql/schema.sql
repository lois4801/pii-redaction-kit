-- PII Detection & Deterministic Redaction Engine — SQLite Schema & Synthetic Audit Seed (pii-redaction-kit)
CREATE TABLE IF NOT EXISTS pii_redaction_events (
    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id TEXT NOT NULL,
    pii_category TEXT NOT NULL,
    risk_score INTEGER NOT NULL,
    decision TEXT NOT NULL CHECK (decision IN ('ALLOW', 'FLAG', 'BLOCK')),
    spend_usd REAL NOT NULL DEFAULT 0.0,
    created_at TEXT NOT NULL
);

INSERT INTO pii_redaction_events (document_id, pii_category, risk_score, decision, spend_usd, created_at) VALUES
('rec-001', 'compliant', 0, 'ALLOW', 0.42, '2027-01-01T10:00:00Z'),
('rec-002', 'email_address', 25, 'FLAG', 1.15, '2027-01-01T10:05:00Z'),
('rec-003', 'ssn_pattern', 65, 'BLOCK', 2.10, '2027-01-01T10:12:00Z'),
('rec-004', 'email_address', 55, 'BLOCK', 0.95, '2027-01-01T10:20:00Z');
