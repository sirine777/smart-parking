import sqlite3
from datetime import datetime

DB_PATH = "parking.db"

class ParkingDB:
    def __init__(self, path=DB_PATH):
        self.path = path
        self.create_tables()

    def connect(self):
        return sqlite3.connect(self.path)

    def create_tables(self):
        with self.connect() as con:
            con.execute("""
                CREATE TABLE IF NOT EXISTS pointages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    plate TEXT NOT NULL,
                    entry_time TEXT NOT NULL,
                    exit_time TEXT,
                    duration_minutes INTEGER,
                    status TEXT NOT NULL DEFAULT 'EN COURS'
                )
            """)
            con.execute("""
                CREATE INDEX IF NOT EXISTS idx_pointages_plate_status
                ON pointages(plate, status)
            """)

    def active_record(self, plate):
        with self.connect() as con:
            return con.execute("""
                SELECT id, plate, entry_time, exit_time, duration_minutes, status
                FROM pointages
                WHERE plate = ? AND status = 'EN COURS'
                ORDER BY id DESC LIMIT 1
            """, (plate,)).fetchone()

    def register_entry(self, plate):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        active = self.active_record(plate)
        if active:
            return False, f"Le véhicule {plate} est déjà dans le parking."
        with self.connect() as con:
            con.execute(
                "INSERT INTO pointages (plate, entry_time, status) VALUES (?, ?, 'EN COURS')",
                (plate, now)
            )
        return True, f"Entrée enregistrée : {plate}"

    def register_exit(self, plate):
        active = self.active_record(plate)
        if not active:
            return False, f"Aucune entrée active trouvée pour {plate}."
        entry_dt = datetime.strptime(active[2], "%Y-%m-%d %H:%M:%S")
        exit_dt = datetime.now()
        minutes = max(0, int((exit_dt - entry_dt).total_seconds() // 60))
        exit_text = exit_dt.strftime("%Y-%m-%d %H:%M:%S")
        with self.connect() as con:
            con.execute("""
                UPDATE pointages
                SET exit_time = ?, duration_minutes = ?, status = 'SORTIE'
                WHERE id = ?
            """, (exit_text, minutes, active[0]))
        return True, f"Sortie enregistrée : {plate} | Durée : {minutes // 60}h {minutes % 60:02d}min"

    def all_records(self, limit=200):
        with self.connect() as con:
            return con.execute("""
                SELECT id, plate, entry_time, exit_time, duration_minutes, status
                FROM pointages ORDER BY id DESC LIMIT ?
            """, (limit,)).fetchall()

    def stats(self):
        with self.connect() as con:
            occupied = con.execute(
                "SELECT COUNT(*) FROM pointages WHERE status='EN COURS'"
            ).fetchone()[0]
            today = datetime.now().strftime("%Y-%m-%d")
            entries = con.execute(
                "SELECT COUNT(*) FROM pointages WHERE substr(entry_time,1,10)=?", (today,)
            ).fetchone()[0]
            exits = con.execute(
                "SELECT COUNT(*) FROM pointages WHERE substr(exit_time,1,10)=?", (today,)
            ).fetchone()[0]
            avg = con.execute(
                "SELECT AVG(duration_minutes) FROM pointages WHERE duration_minutes IS NOT NULL"
            ).fetchone()[0] or 0
        return occupied, entries, exits, int(avg)
