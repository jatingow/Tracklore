PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS artists (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    slug TEXT NOT NULL UNIQUE,
    description TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    artist_id INTEGER REFERENCES artists(id) ON DELETE SET NULL,
    source_name TEXT NOT NULL,
    source_url TEXT NOT NULL,
    content TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS chunks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    chunk_text TEXT NOT NULL,
    embedding_json TEXT
);


-- Individual research claims
CREATE TABLE IF NOT EXISTS claims (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    claim_key TEXT NOT NULL UNIQUE,

    artist_id INTEGER
        REFERENCES artists(id)
        ON DELETE SET NULL,

    claim_text TEXT NOT NULL,

    claim_type TEXT NOT NULL DEFAULT 'fact',

    confidence TEXT NOT NULL DEFAULT 'medium',

    status TEXT NOT NULL DEFAULT 'needs_review',

    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Evidence supporting individual claims
CREATE TABLE IF NOT EXISTS claim_evidence (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    claim_id INTEGER NOT NULL
        REFERENCES claims(id)
        ON DELETE CASCADE,

    document_id INTEGER NOT NULL
        REFERENCES documents(id)
        ON DELETE CASCADE,

    evidence_text TEXT NOT NULL,

    support_type TEXT NOT NULL DEFAULT 'supports',

    UNIQUE(claim_id, document_id, evidence_text)
);

-- Indexes for faster lookups
CREATE INDEX IF NOT EXISTS idx_claims_artist_id
ON claims(artist_id);

CREATE INDEX IF NOT EXISTS idx_claim_evidence_claim_id
ON claim_evidence(claim_id);

CREATE INDEX IF NOT EXISTS idx_chunks_document_id
ON chunks(document_id);
