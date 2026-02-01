# Blockchain-Based Secure Voting System

A **government-grade hackathon MVP** for a secure, tamper-evident voting system using **blockchain principles** (hash chaining only—no cryptocurrency, no MetaMask, no Ethereum). Built with FastAPI (Python), SQLite, and React.

---

## Features

- **Admin**: Secure login, create/manage elections, add/remove candidates, control lifecycle (CREATED → STARTED → PAUSED → ENDED), view voters, voting status, real-time results, blockchain audit.
- **Voter**: Register (name, Gov-ID, password, face image hash), login, face verification, cast one vote per election (then locked), no edit/delete.
- **Blockchain**: Each vote is a block; hash chain with `SHA256(anonymous_voter_hash + candidate_id + timestamp + previous_hash)`; first block uses `previous_hash = "GENESIS"`; admin can run integrity verification (VALID / COMPROMISED).
- **Security**: Passwords and Gov-ID hashed; face image stored only as hash; votes anonymous; duplicate voting prevented at API level.
- **Accessibility**: Voice-guided mode (UI logic), keyboard and large-button navigation, symbol-based candidate display, fully visual confirmations for hearing-impaired, assisted-mode friendly.

---

## Tech Stack

| Layer      | Choice                          |
|-----------|-----------------------------------|
| Backend   | FastAPI (Python)                  |
| Database  | SQLite (or PostgreSQL via env)     |
| Frontend  | React (Vite)                      |
| Security  | SHA-256, bcrypt                   |
| Charts    | Chart.js (react-chartjs-2)        |
| Face MVP  | Image hash only (no raw storage)  |

---

## System Flow

1. **Admin** logs in → creates election and candidates → starts election.
2. **Voter** registers (name, Gov-ID, password, face image) → logs in (Gov-ID + password) → re-uploads face for verification → sees active elections → selects election and candidate → confirms vote → vote is appended as block to chain; voter is locked for that election.
3. **Public** can view read-only results and hash chain on the Transparency page.
4. **Admin** can run blockchain audit to recalculate hashes and see VALID or COMPROMISED.

---

## Security Design

- **Passwords**: Bcrypt-hashed; never stored in plain text.
- **Government ID**: Stored and used in blocks only as SHA-256 hash (anonymous in chain).
- **Face**: Only a hash of the image is stored; no raw image. MVP uses exact-byte hash; future scope: perceptual hash for minor variations.
- **Votes**: One per voter per election; after vote, `has_voted` is set and checked at API level; no vote editing or deletion.
- **Blockchain**: Any change to a block breaks the chain; audit recomputes hashes and flags tampering.

---

## Blockchain Logic

- **Block fields**: `anonymous_voter_hash`, `candidate_id`, `timestamp`, `previous_hash`, `current_hash`, `block_index`.
- **Hash formula**: `current_hash = SHA256(anonymous_voter_hash + candidate_id + timestamp + previous_hash)`.
- **Genesis**: First block has `previous_hash = "GENESIS"`.
- **Integrity**: Admin (and public read-only) can verify; recomputation of hashes detects any modification.

---

## Rural and Disabled Accessibility

- **Rural / assisted**: No smartphone or email required; large buttons and clear labels; logic supports “offline capture, sync later” (implemented at design level; full offline sync is future scope).
- **Blind / visually impaired**: Voice-guided mode toggle (screen-reader friendly), keyboard navigation, large touch targets, audio confirmation message (UI placeholder for TTS).
- **Deaf / hearing-impaired**: Fully visual UI, symbol/number for candidates, clear on-screen confirmations.
- **Assisted mode**: Officer can assist navigation; vote choice is not exposed to officer in flow; security (one vote, hash chain) preserved.

---

## Limitations and Future Scope

- **Current implementation**:
  - Face verification is **hash-based MVP**: same image bytes at registration and login. No real Aadhaar or biometric API.
  - SQLite for simplicity; single-server.
  - No real offline sync; “offline vote capture” is architectural only.
- **Future scope**:
  - Perceptual face hash for lighting/angle tolerance.
  - Optional PostgreSQL and horizontal scaling.
  - Full offline queue and sync for booths.
  - Integration with real identity/biometric APIs where legally and technically available.

---

## Project Structure

```
B-voting/
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI app, CORS, routes
│   │   ├── config.py       # Settings
│   │   ├── database.py     # SQLAlchemy engine, session
│   │   ├── auth.py         # JWT (admin + voter)
│   │   ├── models/         # Admin, Voter, Election, Candidate, VoteBlock, VoterElectionStatus
│   │   ├── schemas/        # Pydantic request/response
│   │   ├── routers/        # admin, voter, public
│   │   ├── services/       # blockchain (create block, verify chain)
│   │   └── utils/          # security (hash), image_hash
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/            # client (adminApi, voterApi, publicApi)
│   │   ├── components/     # Layout
│   │   ├── pages/          # Admin Login, Dashboard; Voter Register, Login, FaceVerify, Voting, Confirm; Public Transparency
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js      # proxy /api -> backend
└── README.md
```

---

## How to Run

**You must run both backend and frontend.** The frontend proxies API calls to the backend; if the backend is not running, you will see "Backend not running" or connection errors on Admin login, Voter login, and the Transparency page.

### 1. Backend (run first)

**Windows (from project root):**
```bash
cd backend
run.bat
```
Or manually:
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Linux/Mac:**
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- API: http://127.0.0.1:8000  
- Docs: http://127.0.0.1:8000/docs  
- Default admin: **admin** / **admin123** (change in production)

### 2. Frontend (run in a second terminal)

```bash
cd frontend
npm install
npm run dev
```

- App: http://localhost:5173  
- API calls are proxied from `/api` to `http://127.0.0.1:8000` in dev.

### First-time flow

1. Open http://localhost:5173 → go to **Admin** → login (admin / admin123).
2. Create an election (e.g. title “Demo”, candidates one per line) and **Start** it.
3. Go to **Voter** → **Register**: name, Gov-ID (e.g. 123456789012), password, upload a face image (any image for demo).
4. **Login** with same Gov-ID and password → **Face verification**: upload the same image → **Vote**: select election and candidate → Confirm.
5. Check **Admin** → Results and Blockchain audit; **Public** → Transparency for read-only results and chain.

---

## APIs (summary)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST   | /admin/login | Admin login |
| POST   | /admin/election/create | Create election + candidates |
| GET    | /admin/elections | List elections |
| POST   | /admin/election/start | Start (body: election_id) |
| POST   | /admin/election/pause | Pause |
| POST   | /admin/election/end | End |
| GET    | /admin/voters | List voters (optional election_id) |
| GET    | /admin/voters/status | Voting status (election_id) |
| GET    | /admin/results | Vote counts (election_id) |
| GET    | /admin/blockchain/audit | Integrity (election_id) |
| POST   | /voter/register | Voter registration |
| POST   | /voter/login | Voter login |
| POST   | /voter/verify-face | Face verification |
| GET    | /voter/elections | Active elections |
| GET    | /voter/election/:id/candidates | Candidates |
| POST   | /voter/vote | Cast vote |
| GET    | /public/elections | List elections (read-only) |
| GET    | /public/results/:id | Results (read-only) |
| GET    | /public/blockchain/:id | Hash chain (read-only) |

---

## License and Disclaimer

This is a **hackathon MVP** for demonstration. It is not connected to any real Aadhaar or government identity API. Face verification is hash-based only. Use strong secrets and proper deployment for any production-like use.
