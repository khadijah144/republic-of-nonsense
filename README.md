# Republic of Nonsense

A satirical civic portal for imaginary disputes, joke documents, and unserious laws. All Republic records are for entertainment and have no real-world authority.

## Run locally

Requirements: Node.js 18+ and Python 3.10+.

```bash
npm install
npm run dev
```

The frontend opens at `http://localhost:3000` and connects to the FastAPI service at `http://localhost:8000` for authentication, voting, disputes, and documents.

Start the FastAPI service in another terminal:

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Copy `.env.example` to `.env` and change `JWT_SECRET` before deploying. The backend creates its tables and demo citizen on startup. Set `DATABASE_URL` to a Postgres SQLAlchemy URL for hosted use. Deploy the frontend from the project root to Vercel and the API from `backend/` to Render or Railway. On the API service, set `CORS_ORIGINS` to `http://localhost:3000,https://republic-of-nonsense.vercel.app`; on Vercel, set `NEXT_PUBLIC_API_URL` to the deployed API base URL, then redeploy the frontend.

## Notes

- The frontend defaults to `http://localhost:8000` for its API; set `NEXT_PUBLIC_API_URL` when deploying to a different host.
- The supplied SVG assets are included unchanged at `public/brand/logo.svg` and `public/brand/stamp.svg`. Their shared orange (`#E87924`) is the accent color.
- Demo state is stored in local storage. Clear site storage to reset it.
- The terminal flow presents demo login and simple registration, while the backend signup/login routes provide hashed-password auth and JWT sessions.
