-- Episodic Memory Table
CREATE TABLE IF NOT EXISTS episodic_memory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    event_type TEXT NOT NULL,
    content TEXT NOT NULL,
    context_metadata JSON
);

-- FTS5 Virtual Table for Episodic Memory Search
CREATE VIRTUAL TABLE IF NOT EXISTS episodic_memory_fts USING fts5(
    content,
    content='episodic_memory',
    content_rowid='id'
);

-- Triggers to keep FTS index synced with episodic_memory
CREATE TRIGGER IF NOT EXISTS episodic_memory_ai AFTER INSERT ON episodic_memory BEGIN
  INSERT INTO episodic_memory_fts(rowid, content) VALUES (new.id, new.content);
END;

CREATE TRIGGER IF NOT EXISTS episodic_memory_ad AFTER DELETE ON episodic_memory BEGIN
  INSERT INTO episodic_memory_fts(episodic_memory_fts, rowid, content) VALUES('delete', old.id, old.content);
END;

CREATE TRIGGER IF NOT EXISTS episodic_memory_au AFTER UPDATE ON episodic_memory BEGIN
  INSERT INTO episodic_memory_fts(episodic_memory_fts, rowid, content) VALUES('delete', old.id, old.content);
  INSERT INTO episodic_memory_fts(rowid, content) VALUES (new.id, new.content);
END;

-- Procedural Memory / Skills Table (agentskills.io standard)
CREATE TABLE IF NOT EXISTS procedural_skills (
    skill_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    version TEXT DEFAULT '1.0.0',
    code_body TEXT NOT NULL,
    dependencies JSON,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- FTS5 Virtual Table for Procedural Skills Search
CREATE VIRTUAL TABLE IF NOT EXISTS procedural_skills_fts USING fts5(
    name,
    description,
    code_body,
    content='procedural_skills',
    content_rowid='rowid'
);

-- Sync Triggers for procedural_skills
CREATE TRIGGER IF NOT EXISTS procedural_skills_ai AFTER INSERT ON procedural_skills BEGIN
  INSERT INTO procedural_skills_fts(rowid, name, description, code_body) VALUES (new.rowid, new.name, new.description, new.code_body);
END;

CREATE TRIGGER IF NOT EXISTS procedural_skills_ad AFTER DELETE ON procedural_skills BEGIN
  INSERT INTO procedural_skills_fts(procedural_skills_fts, rowid, name, description, code_body) VALUES('delete', old.rowid, old.name, old.description, old.code_body);
END;

CREATE TRIGGER IF NOT EXISTS procedural_skills_au AFTER UPDATE ON procedural_skills BEGIN
  INSERT INTO procedural_skills_fts(procedural_skills_fts, rowid, name, description, code_body) VALUES('delete', old.rowid, old.name, old.description, old.code_body);
  INSERT INTO procedural_skills_fts(rowid, name, description, code_body) VALUES (new.rowid, new.name, new.description, new.code_body);
END;
