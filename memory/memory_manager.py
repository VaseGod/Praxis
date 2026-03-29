import sqlite3
import json
import logging
from typing import List, Dict, Any, Optional

logging.basicConfig(level=logging.INFO)

class MemoryManager:
    """Manages cross-session episodic and procedural memory using SQLite FTS5."""

    def __init__(self, db_path: str = "praxis_memory.db", schema_path: str = "schema.sql"):
        self.db_path = db_path
        self._initialize_db(schema_path)

    def _initialize_db(self, schema_path: str):
        try:
            with sqlite3.connect(self.db_path) as conn:
                with open(schema_path, 'r') as f:
                    conn.executescript(f.read())
            logging.info("Database schema initialized successfully.")
        except Exception as e:
            logging.error(f"Failed to initialize database: {e}")

    # --- Episodic Memory Methods ---

    def add_episodic_event(self, session_id: str, event_type: str, content: str, metadata: dict = None) -> int:
        query = '''
            INSERT INTO episodic_memory (session_id, event_type, content, context_metadata)
            VALUES (?, ?, ?, ?)
        '''
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(query, (session_id, event_type, content, json.dumps(metadata or {})))
            conn.commit()
            return cursor.lastrowid

    def search_episodic_memory(self, search_term: str, limit: int = 10) -> List[Dict[str, Any]]:
        query = '''
            SELECT em.id, em.session_id, em.timestamp, em.event_type, em.content, em.context_metadata
            FROM episodic_memory_fts _fts
            JOIN episodic_memory em ON _fts.rowid = em.id
            WHERE episodic_memory_fts MATCH ?
            ORDER BY rank
            LIMIT ?
        '''
        results = []
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(query, (search_term, limit))
            for row in cursor.fetchall():
                results.append(dict(row))
        return results

    # --- Procedural Memory (agentskills.io standard) Methods ---

    def register_skill(self, skill_id: str, name: str, description: str, code_body: str, dependencies: list = None):
        query = '''
            INSERT INTO procedural_skills (skill_id, name, description, code_body, dependencies)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(skill_id) DO UPDATE SET
                name=excluded.name,
                description=excluded.description,
                code_body=excluded.code_body,
                dependencies=excluded.dependencies,
                updated_at=CURRENT_TIMESTAMP
        '''
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(query, (skill_id, name, description, code_body, json.dumps(dependencies or [])))
            conn.commit()

    def retrieve_skill(self, skill_id: str) -> Optional[Dict[str, Any]]:
        query = "SELECT * FROM procedural_skills WHERE skill_id = ?"
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(query, (skill_id,))
            row = cursor.fetchone()
            if row:
                data = dict(row)
                data['dependencies'] = json.loads(data['dependencies']) if data['dependencies'] else []
                return data
            return None

    def search_skills(self, search_term: str, limit: int = 5) -> List[Dict[str, Any]]:
        query = '''
            SELECT ps.skill_id, ps.name, ps.description, ps.version, ps.dependencies
            FROM procedural_skills_fts _fts
            JOIN procedural_skills ps ON _fts.rowid = ps.rowid
            WHERE procedural_skills_fts MATCH ?
            ORDER BY rank
            LIMIT ?
        '''
        results = []
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(query, (search_term, limit))
            for row in cursor.fetchall():
                data = dict(row)
                data['dependencies'] = json.loads(data['dependencies']) if data['dependencies'] else []
                results.append(data)
        return results

if __name__ == "__main__":
    # Example usage
    manager = MemoryManager(db_path="praxis_memory.db", schema_path="schema.sql")
    
    # Registering a skill (agentskills.io format)
    manager.register_skill(
        skill_id="skill_001",
        name="Data Summarization",
        description="Summarizes large datasets into actionable insights using LLM.",
        code_body="def summarize(data):\n    return 'Summary of data'",
        dependencies=["pandas", "numpy"]
    )
    
    # Adding episodic memory
    manager.add_episodic_event(
        session_id="session_foo_bar",
        event_type="user_interaction",
        content="User requested a summary of the Q3 financial report.",
        metadata={"priority": "high"}
    )
    
    # Searching memory
    print("Skill search results:", manager.search_skills("summarize"))
    print("Episodic search results:", manager.search_episodic_memory("financial"))
