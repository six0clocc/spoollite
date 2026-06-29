import os
import sqlite3


class SpoolLiteDatabase:
    def __init__(self, db_path=None):
        self.db_path = db_path or os.path.expanduser(
            "~/.octoprint/data/filamentmanager/filament.db"
        )

    def query(self, sql, args=()):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            cur = conn.execute(sql, args)
            return [dict(row) for row in cur.fetchall()]
        finally:
            conn.close()

    def execute(self, sql, args=()):
        conn = sqlite3.connect(self.db_path)
        try:
            conn.execute(sql, args)
            conn.commit()
        finally:
            conn.close()

    def list_spools(self):
        return self.query("""
            SELECT
                spools.id,
                spools.name,
                spools.cost,
                spools.weight,
                spools.used,
                spools.temp_offset,
                profiles.vendor,
                profiles.material,
                profiles.density,
                profiles.diameter
            FROM spools
            JOIN profiles ON profiles.id = spools.profile_id
            ORDER BY spools.name
        """)

    def get_selected_spool(self):
        rows = self.query("""
            SELECT
                selections.tool,
                selections.client_id,
                spools.id,
                spools.name,
                spools.cost,
                spools.weight,
                spools.used,
                spools.temp_offset,
                profiles.vendor,
                profiles.material,
                profiles.density,
                profiles.diameter
            FROM selections
            LEFT JOIN spools ON spools.id = selections.spool_id
            LEFT JOIN profiles ON profiles.id = spools.profile_id
            WHERE selections.tool = 0
              AND selections.client_id = 'default'
        """)
        return rows[0] if rows else None

    def select_spool(self, spool_id):
        self.execute("""
            REPLACE INTO selections
                (tool, client_id, spool_id)
            VALUES
                (0, 'default', ?)
        """, (spool_id,))
