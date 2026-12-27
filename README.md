# API Monitor

A web app that checks whether a website or API is up or down, shows its response time, and keeps a history of recent checks.

**Live app:** https://sohail8005.github.io/api-monitor/

> The backend runs on Render's free plan, so the first check after a period of inactivity can take about a minute while the server wakes up.

## Architecture

The app has three tiers:

| Tier | Technology | Hosted on | Role |
| --- | --- | --- | --- |
| Frontend | HTML and JavaScript (`index.html`) | GitHub Pages | Takes a URL, shows UP or DOWN, and lists the latest 10 checks |
| Backend | FastAPI (Python), served by Uvicorn (`main.py`) | Render web service | Visits the URL, measures the response, and saves the result |
| Database | PostgreSQL | Render | Stores every check |

```
Browser (index.html)  ->  Render (FastAPI)  ->  target site
                               |
                               v
                          PostgreSQL
```

The target site is the URL the visitor types in. It is separate from the backend server.

## How a check works

1. The visitor types a URL into the page and clicks **Check**.
2. The `check()` function in `index.html` sends a request to the backend with `fetch`: `GET /check?url=<typed URL>`.
3. Uvicorn receives the request, and FastAPI routes it to the `check()` function in `main.py`.
4. The function calls `httpx.get` to visit the target URL and measures the response time.
5. The backend saves one row to the `checks` table: the URL, whether it was up, the status code and the response time.
6. The backend returns the result as JSON, for example `{"url": "https://github.com", "up": true, "status": 200, "response_ms": 250}`.
7. The page reads the JSON with `res.json()` and shows UP or DOWN.
8. The page then requests `/history` and refreshes the list of the latest 10 checks.

## API endpoints

| Endpoint | What it does |
| --- | --- |
| `GET /` | Confirms the server is running |
| `GET /check?url=<url>` | Checks the URL, saves the result, and returns it |
| `GET /history` | Returns the 10 most recent checks |

All checks stay in the database. `/history` only limits how many rows are returned.

## Tech used

FastAPI, Uvicorn, httpx, psycopg, PostgreSQL, GitHub Pages, Render, Git and GitHub

## Configuration

- `DATABASE_URL`: the PostgreSQL connection string. It is set as an environment variable in Render and is never committed to the repository.
- CORS is restricted to `https://sohail8005.github.io`, so only the live page can call the API from a browser.
- Render build command: `pip install -r requirements.txt`
- Render start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
- Render redeploys automatically on every push to GitHub.

## Run the backend locally

```bash
cd backend
py -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:DATABASE_URL = "<your PostgreSQL connection string>"
uvicorn main:app --reload
```

The local server will accept browser calls only from the GitHub Pages origin, so test it with a tool such as a browser address bar or Postman.

## What I learned

- Using Git and GitHub to commit and push code, and how pushes trigger deployments
- Hosting a static frontend on GitHub Pages and a Python backend on Render
- Configuring a Render web service with a build command and a start command
- Connecting a backend to a PostgreSQL database, and keeping the connection string in an environment variable instead of the code
- How a browser, a server and a database talk to each other with HTTP requests and JSON
- Why a database is used for history: data kept in memory is lost on every restart
- Restricting CORS to the frontend's origin
- Still learning: how FastAPI routes requests in more depth
