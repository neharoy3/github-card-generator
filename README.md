# GitHub Card Generator

A vibe-coded GitHub dev card generator built with Gemini CLI, Google ADK, FastAPI, MCP, and a simple React/Tailwind frontend.

It takes a public GitHub username, reads their profile and repositories, generates a personalized HTML dev card, and serves it on demand. Generated cards are not stored on disk.

## Live Demo

https://github-card-frontend-1067074794737.us-central1.run.app/

## Features

- Generate a GitHub profile card from any public username
- AI-generated profile analysis and card theme selection
- Live HTML preview in the browser
- Copyable card URL
- No generated card persistence on disk
- Backend fallback path if the agent pipeline fails

## Tech Stack

- Frontend: HTML, React, Tailwind CSS, Babel
- Backend: FastAPI, Uvicorn
- Agent orchestration: Google ADK
- Tooling: MCP server, Gemini APIs, Requests, python-dotenv
- Deployment: Google Cloud Run

## How It Works

1. Enter a GitHub username in the frontend.
2. The backend calls the agent pipeline.
3. The backend fetches GitHub profile and repository data.
4. Gemini analyzes the profile and picks a card theme.
5. The card is rendered as HTML and returned directly from the API.

Cards are generated at request time and served dynamically.

## Local Development

### Option 1: Run with Docker

```powershell
docker compose up --build
```

Frontend: http://localhost:3000
Backend: http://localhost:8080

### Option 2: Run Without Docker

Open two terminals.

Backend:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn main:app --host 127.0.0.1 --port 8080
```

Frontend:

```powershell
cd frontend
python -m http.server 3000
```

Then open http://localhost:3000

## Environment Variables

Create a root `.env` file with:

```env
GITHUB_TOKEN=your_github_token_here
GOOGLE_API_KEY=your_gemini_api_key_here
```

The backend reads these values at runtime. Do not commit real secrets.

## Project Structure

```text
backend/
  main.py          # FastAPI app
  agent.py         # Google ADK agent setup
  mcp_server.py    # MCP tools for GitHub scraping and card generation
  requirements.txt
  static/
frontend/
  index.html       # Browser UI
```

## Notes

- Generated cards are served dynamically at `/card/{username}`.
- The repo is configured to ignore `.env`, logs, and generated card HTML.
- The original sample card and debug log were removed to keep the repo safe for publishing.

## Example

Try a username like `torvalds`.
