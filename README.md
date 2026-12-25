# Resume and Job Match

Upload a resume, paste a job description and see the fit: matched and missing skills, likely interview questions and, with a Claude API key, suggested rewrites and a study plan.

**Stack:** Python, FastAPI, Pydantic, Claude API (structured output), React, TypeScript, pytest, Docker, GitHub Actions.

## Run it
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r backend/requirements-dev.txt
(cd frontend && npm ci && npm run build)
uvicorn app.main:app --app-dir backend
```
Open http://localhost:8000. API docs are at `/docs`. Run tests with `pytest`.

For front-end development, run `npm run dev` in `frontend/` alongside uvicorn.

## Deploy
The `Dockerfile` builds both parts into one image, and `render.yaml` describes it for Render.

Do **not** set `ANTHROPIC_API_KEY` on a public deployment: every visitor would spend your credit. Leave it unset so visitors use their own key.

## Design decisions
| Decision | Reason | Limit |
|---|---|---|
| Keyword match plus AI | Free, predictable baseline that still works if the model fails | Matches words, not meaning; does not understand "no experience with X" |
| Structured output validated by Pydantic | The UI receives a known shape | The content can still be wrong |
| Prompt forbids invented experience | A resume must stay truthful | Review every rewrite yourself |
| Nothing stored, documents never logged | Resumes hold personal data | No history between visits |
| Upload limits on size, pages and text | Protects the server from oversized files | Long resumes are cut off; scanned PDFs are not read |

There is no login or rate limiting. Add both before real public use.
