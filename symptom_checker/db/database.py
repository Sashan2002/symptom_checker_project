"""
Database Module
Supports Microsoft SQL Server (primary) with SQLite fallback for offline use.
Stores patient history and provides analytics queries.
"""

import sqlite3
import os
import json
from datetime import datetime

DB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
SQLITE_DB = os.path.join(DB_DIR, 'symptom_checker.db')


class DatabaseManager:
    def __init__(self, use_sqlserver: bool = False, sqlserver_config: dict = None):
        """
        use_sqlserver: If True, tries SQL Server first, falls back to SQLite.
        sqlserver_config: dict with keys: server, database, username, password
        """
        self.use_sqlserver = use_sqlserver
        self.sqlserver_config = sqlserver_config or {}
        self.conn = None
        self.db_type = None
        os.makedirs(DB_DIR, exist_ok=True)
        self._connect()
        self._init_tables()

    def _connect(self):
        """Connect to database with fallback logic"""
        if self.use_sqlserver:
            try:
                import pyodbc
                conn_str = (
                    f"DRIVER={{ODBC Driver 17 for SQL Server}};"
                    f"SERVER={self.sqlserver_config.get('server', 'localhost')};"
                    f"DATABASE={self.sqlserver_config.get('database', 'SymptomCheckerDB')};"
                    f"UID={self.sqlserver_config.get('username', 'sa')};"
                    f"PWD={self.sqlserver_config.get('password', '')}"
                )
                self.conn = pyodbc.connect(conn_str)
                self.db_type = 'sqlserver'
                print("[DB] Connected to SQL Server.")
                return
            except Exception as e:
                print(f"[DB] SQL Server failed ({e}), falling back to SQLite.")

        # SQLite fallback
        self.conn = sqlite3.connect(SQLITE_DB, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.db_type = 'sqlite'
        print(f"[DB] Connected to SQLite: {SQLITE_DB}")

    def _init_tables(self):
        """Create tables if they don't exist"""
        cursor = self.conn.cursor()

        if self.db_type == 'sqlite':
            cursor.executescript("""
                CREATE TABLE IF NOT EXISTS patients (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    age INTEGER,
                    gender TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS symptom_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id INTEGER,
                    patient_name TEXT,
                    symptoms_raw TEXT,
                    top_diagnosis TEXT,
                    confidence REAL,
                    severity TEXT,
                    specialist TEXT,
                    all_predictions TEXT,
                    timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(patient_id) REFERENCES patients(id)
                );

                CREATE TABLE IF NOT EXISTS admin_users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                );
            """)

            # Insert default admin
            cursor.execute(
                "INSERT OR IGNORE INTO admin_users (username, password) VALUES (?, ?)",
                ('admin', 'admin123')
            )

        else:
            # SQL Server DDL
            cursor.execute("""
                IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='patients')
                CREATE TABLE patients (
                    id INT IDENTITY(1,1) PRIMARY KEY,
                    name NVARCHAR(100) NOT NULL,
                    age INT,
                    gender NVARCHAR(10),
                    created_at DATETIME DEFAULT GETDATE()
                )
            """)
            cursor.execute("""
                IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='symptom_logs')
                CREATE TABLE symptom_logs (
                    id INT IDENTITY(1,1) PRIMARY KEY,
                    patient_id INT,
                    patient_name NVARCHAR(100),
                    symptoms_raw NVARCHAR(MAX),
                    top_diagnosis NVARCHAR(100),
                    confidence FLOAT,
                    severity NVARCHAR(20),
                    specialist NVARCHAR(100),
                    all_predictions NVARCHAR(MAX),
                    timestamp DATETIME DEFAULT GETDATE()
                )
            """)
            cursor.execute("""
                IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='admin_users')
                CREATE TABLE admin_users (
                    id INT IDENTITY(1,1) PRIMARY KEY,
                    username NVARCHAR(50) UNIQUE NOT NULL,
                    password NVARCHAR(100) NOT NULL,
                    created_at DATETIME DEFAULT GETDATE()
                )
            """)
            cursor.execute("""
                IF NOT EXISTS (SELECT username FROM admin_users WHERE username='admin')
                INSERT INTO admin_users (username, password) VALUES ('admin', 'admin123')
            """)

        self.conn.commit()

    # ─── Patient Methods ───────────────────────────────────────────────────────

    def add_patient(self, name: str, age: int = None, gender: str = None) -> int:
        """Add a new patient record, return patient ID"""
        cursor = self.conn.cursor()
        if self.db_type == 'sqlite':
            cursor.execute(
                "INSERT INTO patients (name, age, gender) VALUES (?, ?, ?)",
                (name, age, gender)
            )
            self.conn.commit()
            return cursor.lastrowid
        else:
            cursor.execute(
                "INSERT INTO patients (name, age, gender) OUTPUT INSERTED.id VALUES (?, ?, ?)",
                (name, age, gender)
            )
            pid = cursor.fetchone()[0]
            self.conn.commit()
            return pid

    def get_or_create_patient(self, name: str, age: int = None, gender: str = None) -> int:
        cursor = self.conn.cursor()
        ph = '?' if self.db_type == 'sqlite' else '?'
        cursor.execute("SELECT id FROM patients WHERE name=?", (name,))
        row = cursor.fetchone()
        if row:
            return row[0]
        return self.add_patient(name, age, gender)

    # ─── Symptom Log Methods ───────────────────────────────────────────────────

    def log_diagnosis(self, patient_name: str, symptoms_raw: str, predictions: list,
                      age: int = None, gender: str = None) -> int:
        """Log a diagnosis result"""
        pid = self.get_or_create_patient(patient_name, age, gender)
        top = predictions[0] if predictions else {}

        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO symptom_logs 
            (patient_id, patient_name, symptoms_raw, top_diagnosis, confidence, severity, specialist, all_predictions, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            pid,
            patient_name,
            symptoms_raw,
            top.get('disease', ''),
            top.get('confidence', 0),
            top.get('severity', ''),
            top.get('specialist', ''),
            json.dumps(predictions),
            datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        ))
        self.conn.commit()
        return cursor.lastrowid

    def get_all_logs(self, limit: int = 500) -> list:
        """Retrieve all symptom logs for admin dashboard"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT id, patient_name, symptoms_raw, top_diagnosis, confidence, severity,
                   specialist, timestamp
            FROM symptom_logs
            ORDER BY timestamp DESC
            LIMIT ?
        """ if self.db_type == 'sqlite' else """
            SELECT TOP(?) id, patient_name, symptoms_raw, top_diagnosis, confidence, severity,
                   specialist, timestamp
            FROM symptom_logs
            ORDER BY timestamp DESC
        """, (limit,))
        return [dict(row) for row in cursor.fetchall()]

    def get_patient_history(self, patient_name: str) -> list:
        """Get diagnosis history for a specific patient"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT id, symptoms_raw, top_diagnosis, confidence, severity, specialist, timestamp
            FROM symptom_logs
            WHERE patient_name = ?
            ORDER BY timestamp DESC
        """, (patient_name,))
        return [dict(row) for row in cursor.fetchall()]

    # ─── Analytics Methods ─────────────────────────────────────────────────────

    def get_statistics(self) -> dict:
        """Return analytics data for admin dashboard"""
        cursor = self.conn.cursor()

        # Total consultations
        cursor.execute("SELECT COUNT(*) FROM symptom_logs")
        total = cursor.fetchone()[0]

        # Total patients
        cursor.execute("SELECT COUNT(DISTINCT patient_name) FROM symptom_logs")
        patients = cursor.fetchone()[0]

        # Top 5 diseases
        cursor.execute("""
            SELECT top_diagnosis, COUNT(*) as count
            FROM symptom_logs
            GROUP BY top_diagnosis
            ORDER BY count DESC
            LIMIT 5
        """ if self.db_type == 'sqlite' else """
            SELECT TOP(5) top_diagnosis, COUNT(*) as count
            FROM symptom_logs
            GROUP BY top_diagnosis
            ORDER BY count DESC
        """)
        top_diseases = [{'disease': r[0], 'count': r[1]} for r in cursor.fetchall()]

        # Severity distribution
        cursor.execute("""
            SELECT severity, COUNT(*) as count
            FROM symptom_logs
            GROUP BY severity
        """)
        severity_dist = {r[0]: r[1] for r in cursor.fetchall()}

        # Daily usage (last 7 days) - SQLite only for simplicity
        if self.db_type == 'sqlite':
            cursor.execute("""
                SELECT DATE(timestamp) as date, COUNT(*) as count
                FROM symptom_logs
                WHERE timestamp >= date('now', '-7 days')
                GROUP BY DATE(timestamp)
                ORDER BY date
            """)
            daily_usage = [{'date': r[0], 'count': r[1]} for r in cursor.fetchall()]
        else:
            daily_usage = []

        return {
            'total_consultations': total,
            'total_patients': patients,
            'top_diseases': top_diseases,
            'severity_distribution': severity_dist,
            'daily_usage': daily_usage
        }

    # ─── Admin Auth ────────────────────────────────────────────────────────────

    def verify_admin(self, username: str, password: str) -> bool:
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT id FROM admin_users WHERE username=? AND password=?",
            (username, password)
        )
        return cursor.fetchone() is not None

    def change_admin_password(self, username: str, new_password: str) -> bool:
        cursor = self.conn.cursor()
        cursor.execute(
            "UPDATE admin_users SET password=? WHERE username=?",
            (new_password, username)
        )
        self.conn.commit()
        return cursor.rowcount > 0

    def delete_log(self, log_id: int) -> bool:
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM symptom_logs WHERE id=?", (log_id,))
        self.conn.commit()
        return cursor.rowcount > 0

    def close(self):
        if self.conn:
            self.conn.close()


# Singleton
_db = None

def get_db() -> DatabaseManager:
    global _db
    if _db is None:
        _db = DatabaseManager(use_sqlserver=False)
    return _db
