# NewsLens 📰🔍

**AI-powered, bias-aware news aggregator.** NewsLens gathers articles from 100+ outlets, summarizes them with AI, labels each source's political lean, and shows the same story from several outlets side by side, so readers get the whole picture instead of an echo chamber.

> 🚧 Work in progress. This README grows with each build phase.

## Tech stack (all on free tiers)

| Layer | Technology |
|---|---|
| Frontend | React 19, Vite, Material UI, React Router, TanStack Query |
| Backend API | Python, FastAPI |
| Ingestion pipeline | Python, RSS feeds, BeautifulSoup/trafilatura, run on GitHub Actions every 30 min |
| Database | PostgreSQL (Neon), with built-in full-text search + `pg_trgm` |
| Cache | Redis (Upstash) |
| AI | Google Gemini API (summaries, bias, topics); TF-IDF + cosine similarity for story clustering |
| Auth | Google OAuth + JWT |
| Email | Brevo (weekly digest) |
| Hosting | Vercel |

## Project structure

```
newslens/
├── frontend/    React + Vite app
├── backend/     FastAPI app (app/main.py)
├── pipeline/    ingestion, AI and clustering jobs
└── data/        source list with bias & trust ratings
```

## Run locally

**Requirements:** Node.js 20+, Python 3.12+

Backend (http://localhost:8000, docs at `/docs`):

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env          # macOS/Linux: cp .env.example .env
uvicorn app.main:app --reload
```

Frontend (http://localhost:5173):

```bash
cd frontend
npm install
npm run dev
```

## Roadmap

- [x] Phase 0: project setup
- [ ] Phase 1: database schema + source list
- [ ] Phase 2: RSS ingestion pipeline
- [ ] Phase 3: feed UI
- [ ] Phase 4: Google sign-in + onboarding
- [ ] Phase 5: AI summaries (Gemini)
- [ ] Phase 6: multi-source story clustering
- [ ] Phase 7: personalization + Redis caching
- [ ] Phase 8: bias filter, reading dashboard, search
- [ ] Phase 9: topic bundles
- [ ] Phase 10: deployment + advanced features
