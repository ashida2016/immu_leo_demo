"""
ImmunoFit Database Module
Handles SQLite initialization, seeding, and helper queries.
"""

import sqlite3
import os
import hashlib
import random
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(__file__), 'immunofit.db')


def get_db():
    """Get a database connection with row factory."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Initialize database schema and seed demo data."""
    conn = get_db()
    cur = conn.cursor()

    # ── Schema ──────────────────────────────────────────────
    cur.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('patient', 'researcher')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            gender TEXT NOT NULL,
            bmi REAL NOT NULL,
            comorbidities TEXT DEFAULT '',
            medications TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS clinical_indicators (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            lymphocytes REAL,
            neutrophils REAL,
            nlr REAL,
            crp REAL,
            il6 REAL,
            tnf_alpha REAL,
            date_recorded DATE NOT NULL,
            FOREIGN KEY (patient_id) REFERENCES patients(id)
        );

        CREATE TABLE IF NOT EXISTS gene_expressions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            gene_name TEXT NOT NULL,
            pre_exercise REAL NOT NULL,
            post_exercise REAL NOT NULL,
            fold_change REAL NOT NULL,
            date_recorded DATE NOT NULL,
            FOREIGN KEY (patient_id) REFERENCES patients(id)
        );

        CREATE TABLE IF NOT EXISTS irs_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            irs_score REAL NOT NULL,
            delta_irs REAL,
            assessment_date DATE NOT NULL,
            recommendations TEXT DEFAULT '',
            report_json TEXT DEFAULT '{}',
            FOREIGN KEY (patient_id) REFERENCES patients(id)
        );
    """)

    # ── Seed data if empty ──────────────────────────────────
    user_count = cur.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if user_count == 0:
        _seed_data(cur)

    conn.commit()
    conn.close()


def _hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def _seed_data(cur):
    """Populate database with realistic demo data."""

    # Users
    users = [
        ('patient1', _hash_password('patient1'), 'patient'),
        ('patient2', _hash_password('patient2'), 'patient'),
        ('patient3', _hash_password('patient3'), 'patient'),
        ('researcher', _hash_password('researcher'), 'researcher'),
        ('admin', _hash_password('admin'), 'researcher'),
    ]
    cur.executemany("INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)", users)

    # Patients
    patients_data = [
        (1, 'James Wilson', 58, 'Male', 26.4, 'Type 2 Diabetes, Hypertension', 'Metformin 500mg, Lisinopril 10mg'),
        (2, 'Sarah Chen', 45, 'Female', 22.1, 'None', 'None'),
        (3, 'Robert Garcia', 67, 'Male', 29.8, 'COPD, Hyperlipidemia', 'Atorvastatin 20mg, Tiotropium'),
        (None, 'Emily Johnson', 52, 'Female', 24.7, 'Rheumatoid Arthritis', 'Methotrexate 15mg'),
        (None, 'Michael Park', 61, 'Male', 31.2, 'Type 2 Diabetes, Obesity', 'Insulin Glargine, Empagliflozin'),
    ]
    for p in patients_data:
        cur.execute(
            "INSERT INTO patients (user_id, name, age, gender, bmi, comorbidities, medications) VALUES (?,?,?,?,?,?,?)",
            p
        )

    # Clinical Indicators – multiple time points per patient
    random.seed(42)
    base_date = datetime(2025, 6, 1)
    for pid in range(1, 6):
        for week in range(8):
            date = (base_date + timedelta(weeks=week)).strftime('%Y-%m-%d')
            lymph = round(random.uniform(0.8, 2.5), 2)
            neut = round(random.uniform(2.0, 7.0), 2)
            nlr = round(neut / lymph, 2)
            crp = round(random.uniform(0.5, 12.0), 2)
            il6 = round(random.uniform(1.0, 15.0), 2)
            tnf = round(random.uniform(5.0, 25.0), 2)
            cur.execute(
                "INSERT INTO clinical_indicators (patient_id, lymphocytes, neutrophils, nlr, crp, il6, tnf_alpha, date_recorded) VALUES (?,?,?,?,?,?,?,?)",
                (pid, lymph, neut, nlr, crp, il6, tnf, date)
            )

    # Gene Expressions
    core_genes = {
        'DCN':   (2.1, 4.8),
        'IFNG':  (3.5, 6.2),
        'CD8A':  (4.0, 7.1),
        'GZMB':  (1.8, 3.9),
        'PDCD1': (5.2, 3.8),
        'CTLA4': (4.6, 3.1),
        'MKI67': (6.0, 4.2),
        'CHEK1': (3.3, 5.7),
        'WEE1':  (4.1, 2.5),
    }
    for pid in range(1, 6):
        for gene, (pre_base, post_base) in core_genes.items():
            pre = round(pre_base + random.uniform(-0.5, 0.5), 2)
            post = round(post_base + random.uniform(-0.5, 0.5), 2)
            fc = round(post / pre, 2) if pre != 0 else 0
            cur.execute(
                "INSERT INTO gene_expressions (patient_id, gene_name, pre_exercise, post_exercise, fold_change, date_recorded) VALUES (?,?,?,?,?,?)",
                (pid, gene, pre, post, fc, '2025-07-20')
            )

    # IRS Records
    for pid in range(1, 6):
        prev_irs = None
        for week in range(8):
            date = (base_date + timedelta(weeks=week)).strftime('%Y-%m-%d')
            irs = round(random.uniform(35, 85), 1)
            delta = round(irs - prev_irs, 1) if prev_irs else 0
            prev_irs = irs
            recs = ''
            if irs < 50:
                recs = 'Consider exercise pre-conditioning before immunotherapy initiation.'
            elif irs < 65:
                recs = 'Moderate immune readiness. Supervised aerobic exercise recommended.'
            else:
                recs = 'Good immune readiness. Maintain current exercise regimen.'

            import json
            report = json.dumps({
                'irs': irs,
                'delta_irs': delta,
                'dcn_status': 'Upregulated' if random.random() > 0.4 else 'Baseline',
                'g2m_arrest': 'Active' if random.random() > 0.5 else 'Inactive',
                'chek1_wee1': 'Engaged' if random.random() > 0.45 else 'Not Engaged',
            })
            cur.execute(
                "INSERT INTO irs_records (patient_id, irs_score, delta_irs, assessment_date, recommendations, report_json) VALUES (?,?,?,?,?,?)",
                (pid, irs, delta, date, recs, report)
            )


def verify_user(username, password):
    """Verify username/password, return user row or None."""
    conn = get_db()
    user = conn.execute(
        "SELECT * FROM users WHERE username = ? AND password_hash = ?",
        (username, _hash_password(password))
    ).fetchone()
    conn.close()
    return user


def get_patients(user_id=None, role='patient'):
    """Get patients list. Researchers see all, patients see only their own."""
    conn = get_db()
    if role == 'researcher':
        patients = conn.execute("SELECT * FROM patients ORDER BY name").fetchall()
    else:
        patients = conn.execute("SELECT * FROM patients WHERE user_id = ?", (user_id,)).fetchall()
    conn.close()
    return patients


def get_patient(patient_id):
    conn = get_db()
    patient = conn.execute("SELECT * FROM patients WHERE id = ?", (patient_id,)).fetchone()
    conn.close()
    return patient


def get_clinical_indicators(patient_id):
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM clinical_indicators WHERE patient_id = ? ORDER BY date_recorded",
        (patient_id,)
    ).fetchall()
    conn.close()
    return rows


def get_gene_expressions(patient_id):
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM gene_expressions WHERE patient_id = ? ORDER BY gene_name",
        (patient_id,)
    ).fetchall()
    conn.close()
    return rows


def get_irs_records(patient_id):
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM irs_records WHERE patient_id = ? ORDER BY assessment_date",
        (patient_id,)
    ).fetchall()
    conn.close()
    return rows
