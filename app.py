"""
ImmunoFit – Flask Application
A clinical-research platform for immune readiness assessment.
"""

from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
import json
import db

app = Flask(__name__)
app.secret_key = 'immunofit-secret-key-2025-change-in-production'


# ── Initialize DB on first request ──────────────────────────
with app.app_context():
    db.init_db()


# ── Auth helpers ────────────────────────────────────────────
def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated


def researcher_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        if session.get('role') != 'researcher':
            flash('Access denied. Research Mode required.', 'error')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated


# ── Routes ──────────────────────────────────────────────────

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        user = db.verify_user(username, password)
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'error')
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


@app.route('/dashboard')
@login_required
def dashboard():
    patients = db.get_patients(session['user_id'], session['role'])
    return render_template('dashboard.html', patients=patients)


# ── Function 1: Patient Mode – Baseline & Clinical ─────────

@app.route('/function1')
@login_required
def function1():
    patient_id = request.args.get('patient_id', type=int)
    patients = db.get_patients(session['user_id'], session['role'])

    patient = None
    indicators = []
    if patient_id:
        patient = db.get_patient(patient_id)
        indicators = db.get_clinical_indicators(patient_id)

    return render_template('function1.html',
                           patients=patients,
                           patient=patient,
                           indicators=indicators)


# ── Function 2: Research Mode – Molecular & Gene Expression ─

@app.route('/function2')
@researcher_required
def function2():
    patient_id = request.args.get('patient_id', type=int)
    patients = db.get_patients(session['user_id'], session['role'])

    patient = None
    indicators = []
    gene_data = []
    if patient_id:
        patient = db.get_patient(patient_id)
        indicators = db.get_clinical_indicators(patient_id)
        gene_data = db.get_gene_expressions(patient_id)

    return render_template('function2.html',
                           patients=patients,
                           patient=patient,
                           indicators=indicators,
                           gene_data=gene_data)


# ── Function 3: Research Mode – Clinical Decision Support ───

@app.route('/function3')
@researcher_required
def function3():
    patient_id = request.args.get('patient_id', type=int)
    patients = db.get_patients(session['user_id'], session['role'])

    patient = None
    irs_data = []
    gene_data = []
    latest_report = {}
    if patient_id:
        patient = db.get_patient(patient_id)
        irs_data = db.get_irs_records(patient_id)
        gene_data = db.get_gene_expressions(patient_id)
        if irs_data:
            latest = irs_data[-1]
            latest_report = json.loads(latest['report_json']) if latest['report_json'] else {}

    return render_template('function3.html',
                           patients=patients,
                           patient=patient,
                           irs_data=irs_data,
                           gene_data=gene_data,
                           latest_report=latest_report)


# ── API endpoints for charts ────────────────────────────────

@app.route('/api/clinical/<int:patient_id>')
@login_required
def api_clinical(patient_id):
    indicators = db.get_clinical_indicators(patient_id)
    data = {
        'dates': [r['date_recorded'] for r in indicators],
        'lymphocytes': [r['lymphocytes'] for r in indicators],
        'neutrophils': [r['neutrophils'] for r in indicators],
        'nlr': [r['nlr'] for r in indicators],
        'crp': [r['crp'] for r in indicators],
        'il6': [r['il6'] for r in indicators],
        'tnf_alpha': [r['tnf_alpha'] for r in indicators],
    }
    return jsonify(data)


@app.route('/api/genes/<int:patient_id>')
@researcher_required
def api_genes(patient_id):
    genes = db.get_gene_expressions(patient_id)
    data = {
        'genes': [g['gene_name'] for g in genes],
        'pre_exercise': [g['pre_exercise'] for g in genes],
        'post_exercise': [g['post_exercise'] for g in genes],
        'fold_change': [g['fold_change'] for g in genes],
    }
    return jsonify(data)


@app.route('/api/irs/<int:patient_id>')
@researcher_required
def api_irs(patient_id):
    records = db.get_irs_records(patient_id)
    data = {
        'dates': [r['assessment_date'] for r in records],
        'irs': [r['irs_score'] for r in records],
        'delta_irs': [r['delta_irs'] for r in records],
    }
    return jsonify(data)


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
