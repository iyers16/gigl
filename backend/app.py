import os
import re
import json
import sqlite3
import secrets
import requests
import pdfplumber
from io import BytesIO
from datetime import datetime
from functools import wraps
from bs4 import BeautifulSoup
from flask import Flask, request, jsonify, g
from flask_cors import CORS

app = Flask(__name__)
CORS(app, supports_credentials=True)
app.secret_key = os.environ.get("SECRET_KEY", secrets.token_hex(32))

DATABASE = os.path.join(os.path.dirname(__file__), "gigl.db")
BASE_URL  = "https://dossieretudiant.polymtl.ca/WebEtudiant7"

PASSING_GRADES = {"A*","A+","A","A-","B+","B","B-","C+","C","C-","D+","D","D-","X","P"}

# ─── COURSE GRAPH ─────────────────────────────────────────────────────────────

COURSES = {
    "INF1007":  {"title":"Intro. à la programmation",            "credits_required":0,  "prereqs":[],                         "coreqs":[]},
    "INF1500":  {"title":"Logique des systèmes numériques",       "credits_required":0,  "prereqs":[],                         "coreqs":[]},
    "MTH1008":  {"title":"Algèbre linéaire appliquée",            "credits_required":0,  "prereqs":[],                         "coreqs":[]},
    "INF3005I": {"title":"Épreuves initiales de comm. écrite",    "credits_required":0,  "prereqs":[],                         "coreqs":[]},
    "INF1040":  {"title":"Intro. à l'ingénierie informatique",    "credits_required":0,  "prereqs":[],                         "coreqs":[]},
    "INF1015":  {"title":"Prog. orientée objet avancée",          "credits_required":0,  "prereqs":["INF1007"],                "coreqs":[]},
    "INF1600":  {"title":"Architecture des micro-ordinateurs",    "credits_required":0,  "prereqs":["INF1500"],                "coreqs":[]},
    "LOG1810":  {"title":"Structures discrètes",                  "credits_required":0,  "prereqs":[],                         "coreqs":[]},
    "INF3005A": {"title":"Ateliers en communication (CÉO)",       "credits_required":0,  "prereqs":["INF3005I"],               "coreqs":[]},
    "INF2205":  {"title":"Hab. travail en équipe collaboratif",   "credits_required":0,  "prereqs":["INF1040"],                "coreqs":["INF1600"]},
    "INF1900":  {"title":"Projet initial de système embarqué",    "credits_required":0,  "prereqs":["INF1040"],                "coreqs":["INF1600","INF2205"]},
    "INF2010":  {"title":"Structures de données et algorithmes",  "credits_required":0,  "prereqs":["INF1015"],                "coreqs":["LOG1810"]},
    "INF3500":  {"title":"Conc. réalis. syst. numériques",        "credits_required":0,  "prereqs":["INF1015","INF1600"],      "coreqs":[]},
    "LOG2400":  {"title":"Analyse et conception de logiciels",    "credits_required":0,  "prereqs":["INF1900","INF1600"],      "coreqs":[]},
    "LOG2440":  {"title":"Méth. conception app. Web",             "credits_required":0,  "prereqs":[],                         "coreqs":["LOG2400"]},
    "GCH2730":  {"title":"Énergie et DD dans les syst. info.",    "credits_required":0,  "prereqs":[],                         "coreqs":[]},
    "INF2610":  {"title":"Noyau d'un système d'exploitation",     "credits_required":40, "prereqs":["INF3500","INF1015"],      "coreqs":[]},
    "MTH2304":  {"title":"Probabilités et statistique appl.",     "credits_required":40, "prereqs":["MTH1008","INF2010"],      "coreqs":[]},
    "INF3405":  {"title":"Réseaux informatiques",                 "credits_required":40, "prereqs":["INF1015"],                "coreqs":[]},
    "SSH3501":  {"title":"Éthique appliquée à l'ingénierie",      "credits_required":40, "prereqs":["MTH1008","INF2010"],      "coreqs":[]},
    "LOG2990":  {"title":"Projet logiciel d'application Web",     "credits_required":40, "prereqs":["INF2010","LOG2440"],      "coreqs":[]},
    "INF3710":  {"title":"Fichiers et bases de données",          "credits_required":0,  "prereqs":["INF2010"],                "coreqs":[]},
    "INF2705":  {"title":"Infographie",                           "credits_required":0,  "prereqs":["MTH1008","INF2010"],      "coreqs":[]},
    "INF3610":  {"title":"Systèmes embarqués",                    "credits_required":0,  "prereqs":["INF2610","INF3500"],      "coreqs":[]},
    "INF4420A": {"title":"Sécurité informatique",                 "credits_required":0,  "prereqs":["INF2610","INF3405"],      "coreqs":[]},
    "INF3995":  {"title":"Projet de conception d'un syst. inf.",  "credits_required":0,  "prereqs":["INF3405","LOG2990"],      "coreqs":["INF3005"]},
    "ST01-INF": {"title":"Stage",                                 "credits_required":55, "prereqs":[],                         "coreqs":[]},
    "INF3005":  {"title":"Communication écrite et orale",         "credits_required":0,  "prereqs":["INF3005A"],               "coreqs":["INF3995"]},
    "SSH3201":  {"title":"Économique de l'ingénieur",             "credits_required":0,  "prereqs":[],                         "coreqs":[]},
    "INF8175":  {"title":"I.A. méth. et algorithmes",             "credits_required":0,  "prereqs":[],                         "coreqs":[]},
    "INF8770":  {"title":"Techno. multimédia",                    "credits_required":0,  "prereqs":[],                         "coreqs":[]},
    "INF8480":  {"title":"Syst. répartis infronuagique",          "credits_required":0,  "prereqs":["INF3405"],                "coreqs":[]},
    "INF8601":  {"title":"Systèmes inform. parallèles",           "credits_required":70, "prereqs":["INF2010","LOG1810"],      "coreqs":[]},
    "INF8500":  {"title":"Syst. emb.: conc. et vérif.",           "credits_required":70, "prereqs":["INF3610"],                "coreqs":[]},
    "INF8402":  {"title":"Sécur. rés. fixes et mobiles",          "credits_required":70, "prereqs":["INF3405"],                "coreqs":[]},
    "INF8505":  {"title":"Process. embarqués config.",            "credits_required":70, "prereqs":["INF3610"],                "coreqs":[]},
    "INF8970":  {"title":"Projet final de génie inform. (6cr)",   "credits_required":95, "prereqs":["INF3995"],                "coreqs":[]},
    "INF8775":  {"title":"Anal. et concept. d'algo.",             "credits_required":70, "prereqs":["INF2010","LOG1810"],      "coreqs":[]},
    "INF8225":  {"title":"IA tech. prob. et d'appren.",           "credits_required":70, "prereqs":["MTH2304","INF2010"],      "coreqs":[]},
    "INF8405":  {"title":"Informatique mobile",                   "credits_required":70, "prereqs":["INF3405"],                "coreqs":[]},
    "INF8971":  {"title":"Projet intégr. dév. durable (6cr)",     "credits_required":85, "prereqs":["INF3995"],                "coreqs":[]},
    "SSH3100":  {"title":"Sociologie de la technologie",          "credits_required":0,  "prereqs":[],                         "coreqs":[]},
}

# ─── DATABASE ─────────────────────────────────────────────────────────────────

def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_db(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()

def init_db():
    with app.app_context():
        db = get_db()
        db.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                matricule   TEXT    UNIQUE NOT NULL,
                code        TEXT    NOT NULL,
                created_at  TEXT    NOT NULL
            );
            CREATE TABLE IF NOT EXISTS sessions (
                token       TEXT    PRIMARY KEY,
                matricule   TEXT    NOT NULL,
                created_at  TEXT    NOT NULL
            );
            CREATE TABLE IF NOT EXISTS snapshots (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                matricule   TEXT    NOT NULL,
                data        TEXT    NOT NULL,
                fetched_at  TEXT    NOT NULL
            );
        """)
        db.commit()

def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        if not token:
            return jsonify({"error": "Unauthorized"}), 401
        db  = get_db()
        row = db.execute("SELECT matricule FROM sessions WHERE token=?", (token,)).fetchone()
        if not row:
            return jsonify({"error": "Unauthorized"}), 401
        g.matricule = row["matricule"]
        return f(*args, **kwargs)
    return decorated

# ─── SCRAPING LOGIC ───────────────────────────────────────────────────────────

def poly_login(code, nip, naissance):
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0",
        "Content-Type": "application/x-www-form-urlencoded",
        "Referer": f"{BASE_URL}/poly.html",
    })
    resp = session.post(
        f"{BASE_URL}/ValidationServlet",
        data={"code": code, "nip": nip, "naissance": naissance},
        allow_redirects=True,
    )
    resp.encoding = "ISO-8859-1"
    soup = BeautifulSoup(resp.text, "lxml")
    if soup.find("input", {"name": "nip"}):
        error_el = soup.find(id="msgErrorNip") or soup.find(id="msgErrorCode") or soup.find(id="msgError")
        msg = error_el.get_text(strip=True) if error_el else "Unknown error"
        raise ValueError(msg)
    matricule_el = soup.find("div", class_="profile")
    matricule = None
    if matricule_el:
        text = matricule_el.get_text()
        parts = text.replace("Matricule:", "").strip().split()
        if parts:
            matricule = parts[0]
    return session, soup, matricule

def fetch_bulletin(session, dashboard_soup, program_code="01"):
    payload = {}
    for inp in dashboard_soup.find_all("input", {"type": "hidden"}):
        name = inp.get("name")
        if name:
            payload[name] = inp.get("value", "")
    payload["codeProgrammesBulletin"] = program_code
    resp = session.post(f"{BASE_URL}/AfficheBulletinServlet", data=payload)
    return resp.content

def parse_courses(pdf_bytes):
    courses = []
    in_choix = False
    with pdfplumber.open(BytesIO(pdf_bytes)) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            for line in text.splitlines():
                line = line.strip()
                if "CHOIX DE COURS" in line:
                    in_choix = True
                if in_choix:
                    continue
                match = re.match(
                    r'^([A-Z]{2,6}\d{3,5}[A-Z]?(?:-[A-Z]+)?)\s+'
                    r'(.+?)\s+(\d+)\s+'
                    r'([A-Z][+\-]?|X|R|P|F)\s*'
                    r'([\d,]+)?\s*(OB|AC|OP|FA)?',
                    line
                )
                if match:
                    code  = match.group(1)
                    grade = match.group(4)
                    if code.startswith("STG") or grade not in PASSING_GRADES:
                        continue
                    courses.append({
                        "code":    code,
                        "title":   match.group(2).strip(),
                        "credits": int(match.group(3)),
                        "grade":   grade,
                    })
    return courses

def analyze_prerequisites(completed_courses):
    completed_codes = {c["code"] for c in completed_courses}
    total_credits   = sum(c["credits"] for c in completed_courses)
    unlocked, locked, done = [], [], []

    for code, info in COURSES.items():
        if code in completed_codes:
            done.append(code)
            continue
        issues = []
        if info["credits_required"] > 0 and total_credits < info["credits_required"]:
            issues.append({"type": "credit_gate", "need": info["credits_required"], "have": total_credits})
        unmet_prereqs = [p for p in info["prereqs"] if p not in completed_codes]
        if unmet_prereqs:
            issues.append({"type": "missing_prereqs", "courses": unmet_prereqs})
        unmet_coreqs = [c for c in info["coreqs"] if c not in completed_codes]
        entry = {
            "code":             code,
            "title":            info["title"],
            "credits_required": info["credits_required"],
            "prereqs":          info["prereqs"],
            "coreqs":           info["coreqs"],
            "unmet_coreqs":     unmet_coreqs,
        }
        if issues:
            entry["issues"] = issues
            locked.append(entry)
        else:
            unlocked.append(entry)

    return done, unlocked, locked, total_credits

def build_snapshot(code, nip, naissance):
    poly_session, dashboard_soup, matricule = poly_login(code, nip, naissance)
    pdf_bytes        = fetch_bulletin(poly_session, dashboard_soup)
    completed        = parse_courses(pdf_bytes)
    done, unlocked, locked, total = analyze_prerequisites(completed)
    return matricule, {
        "matricule":     matricule,
        "total_credits": total,
        "completed":     completed,
        "unlocked":      unlocked,
        "locked":        locked,
        "fetched_at":    datetime.utcnow().isoformat(),
    }

# ─── ROUTES ───────────────────────────────────────────────────────────────────

@app.route("/api/login", methods=["POST"])
def api_login():
    body      = request.get_json()
    code      = body.get("code", "").strip()
    nip       = body.get("nip", "").strip()
    naissance = body.get("naissance", "").strip()

    if not code or not nip or not naissance:
        return jsonify({"error": "All three fields are required"}), 400

    try:
        matricule, snapshot = build_snapshot(code, nip, naissance)
    except ValueError as e:
        return jsonify({"error": str(e)}), 401
    except Exception as e:
        return jsonify({"error": f"Scraping failed: {str(e)}"}), 500

    db = get_db()

    # Upsert user
    db.execute(
        "INSERT INTO users (matricule, code, created_at) VALUES (?,?,?) "
        "ON CONFLICT(matricule) DO UPDATE SET code=excluded.code",
        (matricule, code, datetime.utcnow().isoformat())
    )

    # Store snapshot
    db.execute(
        "INSERT INTO snapshots (matricule, data, fetched_at) VALUES (?,?,?)",
        (matricule, json.dumps(snapshot, ensure_ascii=False), datetime.utcnow().isoformat())
    )

    # Create session token
    token = secrets.token_hex(32)
    db.execute(
        "INSERT INTO sessions (token, matricule, created_at) VALUES (?,?,?)",
        (token, matricule, datetime.utcnow().isoformat())
    )
    db.commit()

    return jsonify({"token": token, "data": snapshot})

@app.route("/api/me", methods=["GET"])
@require_auth
def api_me():
    db  = get_db()
    row = db.execute(
        "SELECT data FROM snapshots WHERE matricule=? ORDER BY fetched_at DESC LIMIT 1",
        (g.matricule,)
    ).fetchone()
    if not row:
        return jsonify({"error": "No data found"}), 404
    return jsonify(json.loads(row["data"]))

@app.route("/api/refresh", methods=["POST"])
@require_auth
def api_refresh():
    db   = get_db()
    user = db.execute("SELECT code FROM users WHERE matricule=?", (g.matricule,)).fetchone()
    if not user:
        return jsonify({"error": "User not found"}), 404
    body      = request.get_json() or {}
    nip       = body.get("nip", "").strip()
    naissance = body.get("naissance", "").strip()
    if not nip or not naissance:
        return jsonify({"error": "nip and naissance required to refresh"}), 400
    try:
        _, snapshot = build_snapshot(user["code"], nip, naissance)
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    db.execute(
        "INSERT INTO snapshots (matricule, data, fetched_at) VALUES (?,?,?)",
        (g.matricule, json.dumps(snapshot, ensure_ascii=False), datetime.utcnow().isoformat())
    )
    db.commit()
    return jsonify(snapshot)

@app.route("/api/logout", methods=["POST"])
@require_auth
def api_logout():
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    get_db().execute("DELETE FROM sessions WHERE token=?", (token,))
    get_db().commit()
    return jsonify({"ok": True})

# ─── INIT ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="0.0.0.0", port=5000)