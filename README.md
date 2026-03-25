# GIGL — Guide Informatique de Génie de Lecture

A personal dashboard for Polytechnique Montréal students in the Génie informatique program. Logs into your dossier étudiant, parses your bulletin cumulatif PDF, and shows you a clean view of every course you've completed, every course you can take right now, and every course still locked behind prerequisites or credit gates.

---

## What it does

- Authenticates against `dossieretudiant.polymtl.ca` using your three login fields
- Fetches and parses your bulletin cumulatif PDF entirely server-side
- Analyzes the full prerequisite and corequisite graph for the Génie informatique program (Cohorte 2023, `inf23a`)
- Stores a session token and a snapshot of your data in a local SQLite database so you stay logged in on refresh
- Presents everything in a React dashboard: completed courses, available courses, locked courses, and your credit progression toward the 105-credit degree

> **Your credentials are never stored.** Only your matricule and access code are saved in the local database. Your password and date of birth are used once per login to fetch the PDF and are never written to disk.

---

## Project structure

```
gigl/
├── backend/
│   ├── app.py            # Flask API — scraping, parsing, auth, SQLite
│   └── gigl.db           # auto-created on first run
└── frontend/
    ├── src/
    │   ├── App.jsx
    │   ├── Login.jsx
    │   ├── Dashboard.jsx
    │   ├── main.jsx
    │   └── index.css
    ├── index.html
    ├── vite.config.js
    └── package.json
```

---

## Prerequisites

- A Polytechnique Montréal student account

---

## Getting Started

### Option A: Docker (Recommended)

The easiest way to run the app is with Docker Compose.

```bash
git clone https://github.com/yourusername/gigl.git
cd gigl
docker-compose up
```

- **Frontend:** `http://localhost:5173`
- **Backend API:** `http://localhost:5000`

---

### Option B: Manual Setup

**Requires:** Python 3.12+, Node.js 22+, npm 9+

1. **Clone the repo:**
   ```bash
   git clone https://github.com/yourusername/gigl.git
   cd gigl
   ```

2. **Backend:**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   pip install flask flask-cors requests pdfplumber beautifulsoup4 lxml
   python app.py
   ```
   *API will start at `http://localhost:5000`*

3. **Frontend:**
   ```bash
   cd ../frontend
   npm install
   npm run dev
   ```
   *App will start at `http://localhost:5173`*

---

## Usage

1. Open `http://localhost:5173` in your browser
2. Enter your Polytechnique Montréal credentials:
   - **Code d'accès** — your login username (e.g. `jsmith`)
   - **Mot de passe** — your portal password
   - **Date de naissance** — in `AAAAMMJJ` format (e.g. `20040316`)
3. Watch the loading screen as your bulletin is fetched and parsed
4. Explore your dashboard:
   - **Complétés** — every course you've passed with its grade and credits
   - **Disponibles** — courses you can enroll in right now, with prereq and coreq info
   - **Verrouillés** — courses still locked, showing exactly what's missing

---

## API endpoints

| Method | Route           | Auth required | Description                          |
|--------|-----------------|---------------|--------------------------------------|
| POST   | `/api/login`    | No            | Login, scrape bulletin, return token |
| GET    | `/api/me`       | Yes           | Return latest cached snapshot        |
| POST   | `/api/refresh`  | Yes           | Re-scrape and update snapshot        |
| POST   | `/api/logout`   | Yes           | Invalidate session token             |

Auth is done via `Authorization: Bearer <token>` header.

---

## Environment variables

By default the app generates a random `SECRET_KEY` on each start. For a stable key across restarts, set it in your environment before running:

```bash
export SECRET_KEY=your_random_secret_here   # macOS / Linux
set SECRET_KEY=your_random_secret_here      # Windows
```

---

## .gitignore

Create a `.gitignore` at the project root with at minimum:

```
# Python
backend/venv/
backend/__pycache__/
backend/*.pyc
backend/gigl.db
backend/bulletin.pdf
backend/courses.json
backend/output.json

# Node
frontend/node_modules/
frontend/dist/

# Env
.env
*.env
```

---

## Notes

- This tool is built for the **Génie informatique** program, **Cohorte 2023** (`inf23a` flowchart). The prerequisite graph may differ for earlier cohorts.
- The 8000-series elective courses require 70 cumulative credits — this gate is enforced in the analysis.
- Stage courses (STGF1-INF, STGO2-INF) are excluded from the credit count as they belong to a separate microprogramme.
- The degree requires **105 credits** total. The progress bar reflects this.

---

## License

MIT