# Findings

Issues identified in the codebase during review.

> **Note:** The first batch of commits was done without seeing the full instructions, LinkedIn collapsed the image with the task details. Once I got the complete instructions, I added the tagging feature as requested and documented the remaining issues here instead of fixing everything blindly. Sorry for the confusion!

---

## Fixed Issues

- [x] **SQL Injection in search** - `backend/app/routes/search.py` - Query was built with string interpolation, allowing injection attacks. Now uses parameterized queries with escaped wildcards.

- [x] **No file validation on upload** - `backend/app/routes/documents.py` - Any file type could be uploaded. Now validates PDF extension and content-type before processing.

- [x] **No file size limit** - `backend/app/routes/documents.py` - Large files could crash the server or fill disk. Added configurable MAX_UPLOAD_BYTES limit with streaming upload.

- [x] **Temp files not cleaned up** - `backend/app/routes/documents.py` - Uploaded files stayed on disk after processing. Now removes temp files in a finally block.

- [x] **Corrupted PDFs crash the server** - `backend/app/services/pdf_processor.py` - Invalid PDFs caused unhandled exceptions. Now catches errors and returns a proper 400 response.

- [x] **Frontend swallows API errors** - `frontend/src/api.js` - Users saw generic "failed" messages. Now parses and displays the actual error from the backend.

- [x] **Config not reading from environment** - `backend/app/config.py` - Settings were hardcoded. Now reads DATABASE_URL, SECRET_KEY, UPLOAD_DIR from env vars.

- [x] **N+1 queries on document list** - `backend/app/routes/documents.py` - Each document triggered a separate query for its status. Now uses eager loading.

---

## Open Issues

- [ ] **CORS allows all origins** - `backend/app/main.py` - Set to `allow_origins=["*"]`, any website can make requests to the API.

- [ ] **No authentication** - All routes are public. Anyone can upload, view, or delete documents.

- [ ] **No rate limiting** - API can be spammed without restriction.

- [ ] **No pagination** - `GET /documents` returns all documents at once, will get slow with many records.

- [ ] **Search loads full content** - `backend/app/routes/search.py` - Fetches entire document content just to show a 200-char snippet.

- [ ] **Hardcoded secrets in defaults** - `backend/app/config.py` - Default SECRET_KEY and DATABASE_URL contain placeholder credentials that could leak if env vars aren't set.
