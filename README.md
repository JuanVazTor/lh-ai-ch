# DocProc — Engineering Challenge

A document processing system with intentional bugs, missing features, and rough edges. Your job: find the problems, fix them, and ship a feature.

## The Product

DocProc lets users upload PDF documents, search across their content, and manage a personal document library. Think of it as a lightweight internal tool for teams that need to quickly find information buried in PDFs.

The codebase is functional — you can upload, view, search, and delete documents. But it was built fast, and it shows.

## Your Task

There are three parts to this challenge. Each one tells us something different about how you work.

### Part 1: Find & Fix the Bugs

The application has **several intentional bugs and issues** across the frontend, backend, and infrastructure layers. Some are obvious, some are subtle. We're not going to tell you what they are.

Run the app. Use it. Break it. Read the code critically.

You might find issues in areas like:
- API error handling and edge cases
- Frontend state management and UX gaps
- Database operations and data integrity
- Docker configuration and service reliability
- Input validation and security concerns

**Document every issue you find**, even ones you don't have time to fix. Seeing what you *notice* matters as much as what you *fix*.

### Part 2: Add the Tags Feature

Users want to organize their documents with **tags** — simple text labels they can attach to any document.

**Requirements:**
- Users can add one or more tags when uploading a document
- Users can add/remove tags from existing documents
- Users can filter the document list by tag
- Tags should be searchable alongside document content
- The UI should make tagging feel fast and natural (think: how Gmail labels work, not how a form works)

**You own the full implementation** - database schema, API endpoints, frontend components, and any migrations needed. Make deliberate choices about the data model and explain them.

### Part 3: Polish & Product Thinking

Beyond bugs and the tags feature, show us how you think about product quality:

- Are there loading states, empty states, error states that are missing?
- Is the UI responsive? Accessible?
- Are there small UX wins you can ship quickly?
- Would you refactor anything for maintainability?

You don't need to rebuild the whole app. Targeted improvements that show taste and judgment are better than a complete overhaul.

## Getting Started

### Prerequisites
- Docker and Docker Compose installed
- Git

### Running the Application

```bash
git clone <repository-url>
cd docproc
docker-compose up --build
```

| Service | URL |
|---------|-----|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| API Docs (Swagger) | http://localhost:8000/docs |

### Development (without Docker)

**Backend:**
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI (Python 3.11+), SQLAlchemy 2.0 (async), PostgreSQL |
| Frontend | React 18, Vite, React Router |
| Infrastructure | Docker, Docker Compose |

**Allowed additions:** Any libraries you'd use in production. If you add something, tell us why in your rationale.

**Not allowed:** Replacing core technologies (e.g., swapping FastAPI for Django, or React for Vue).

## API Endpoints

### Documents

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/documents` | Upload a PDF document |
| GET | `/documents` | List all documents |
| GET | `/documents/{id}` | Get document details |
| DELETE | `/documents/{id}` | Delete a document |

### Search

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/search?q={query}` | Search documents by content |

### Health

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check endpoint |

---

## Project Structure

```
docproc/
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI application
│   │   ├── config.py         # Configuration
│   │   ├── database.py       # Database setup
│   │   ├── models.py         # SQLAlchemy models
│   │   ├── schemas.py        # Pydantic schemas
│   │   ├── routes/           # API routes
│   │   └── services/         # Business logic
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── api.js            # API client
│   │   └── App.jsx           # Main application
│   ├── Dockerfile
│   └── package.json
├── scripts/
│   └── seed_data.py          # Test data seeding
├── docker-compose.yml
└── README.md
```

### Environment Variables

| Variable | Layer | Description | Default |
|----------|-------|-------------|---------|
| `DATABASE_URL` | Backend | PostgreSQL connection string | See docker-compose.yml |
| `VITE_API_URL` | Frontend | Backend API URL | `http://localhost:8000` |

## Deliverables

### 1. GitHub Repository
- Fork this repo (or create a fresh one with this as the starting point)
- **Clear, atomic commits** that show your process — we read commit history
- A working `docker-compose up --build` that runs everything
- Update this README with any setup changes your version requires

### 2. Bug Report & Design Rationale (written, in the repo)

Include a `NOTES.md` file covering:

**Bug Report**
- Every bug/issue you found, with a brief description
- Severity assessment (critical / moderate / minor)
- Which ones you fixed, which ones you'd fix with more time

**Tags Feature — Design Decisions**
- Why you chose your data model (e.g., join table vs. array column vs. JSON field)
- Any trade-offs you considered (query performance, flexibility, simplicity)
- What you'd add with more time (tag colors? autocomplete? bulk operations?)

**General Rationale**
- What UX or code quality improvements you made and why
- What you deliberately scoped out and why

Keep it concise — 800 words max total. We value clear thinking over volume.

### 3. Loom Video (5–8 minutes)

Walk us through your work as if you're presenting to a teammate. We want to understand **how you think**, not just what you built.
Cover these:

1. **Your process** - How did you approach the challenge? What did you do first? How did you prioritize?
2. **Bug discovery** - Pick 2-3 bugs and walk us through how you found them. What made you look there? What was your debugging process?
3. **Tags implementation** - Demo the feature end-to-end. Explain a technical decision you made and why.
4. **Something you're proud of** - Show us one thing we might miss just clicking around. A subtle interaction, a clever fix, a smart refactor.

Don't script it. Authentic > polished.

## What We're Evaluating

### Debugging & Problem Solving
Can you systematically find issues in an unfamiliar codebase? Do you understand *why* something is broken, not just *that* it's broken?

### Full-Stack Implementation
Can you ship a feature end-to-end — schema design, API, frontend, wiring it all together? Are your choices pragmatic and well-reasoned?

### Code Quality
Is your code readable, well-structured, and maintainable? Do your commits tell a clear story? Would a teammate enjoy reviewing your PR?

### Product Sensibility
Do you notice UX gaps? Do you handle edge cases? Do your improvements make the app feel *better* to use, not just more technically correct?

### Communication
Can you explain your thinking clearly, in writing and on video? Can you articulate trade-offs without over-engineering the explanation?

## Time Budget

**4–6 hours.** Stop there. We mean it.

If you're past 6 hours, stop. A well-executed subset beats a sprawling, half-finished attempt. Scope down if needed: skip the last UX polish, leave a bug documented-but-unfixed, note what you'd do next. We'd rather see judgment than sprawl.

A few signals that matter more than completeness:
- A clean bug report with good severity assessments, even if not all bugs are fixed
- A working tags feature with a thoughtful data model, even if the UI isn't pixel-perfect
- A Loom that shows clear thinking, even if it's informal

---

## Questions?

Reply to the challenge email. We're happy to clarify anything. Asking good questions is a signal, not a weakness.

Good luck. We're genuinely excited to see how you approach this.
