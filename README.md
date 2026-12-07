# Sudoku Solver

A high-performance Sudoku solver featuring a constraint-propagation and backtracking search algorithm implemented in Python, paired with an interactive React frontend and FastAPI backend.

## Current Project Status

* **Backend (Incomplete):** FastAPI server (`api.py`) hosting endpoints for solving puzzles (`/solve`), serving locally stored puzzles (`/getSavedBoard`), and a legacy live-fetch endpoint (`/getBoard`). Adding custom CNN model to support user submitted puzzles by image.
* **Frontend (Complete):** React and Tailwind CSS interface supporting automatic solving, board clearing, and dynamic puzzle fetching from the backend's local puzzle store.
* **Core Engine:** Implements Peter Norvig’s constraint propagation (eliminating impossible values) combined with recursive depth-first search.

## Tech Stack

* **Backend:** Python, FastAPI, Uvicorn, Pydantic, Requests, PyTorch,
  * Constraint propagation and recursive search algorithms
  * REST API endpoints with CORS configuration
  * Local puzzle store (`puzzles.json`) with a refresh CLI
  * Custom CNN digit classifier (SudokuCNN) trained on MNIST
* **Frontend:** React, Next.js, Tailwind CSS
  * Grid-based interactive UI with centralized error handling

## How It Works

1. **Board Ingestion:** The frontend asks `/getSavedBoard` for a new puzzle; the backend picks a random board from `backend/puzzles.json` (no external API call). `POST /solve` also accepts any manually entered 9x9 board.
2. **Constraint Mapping:** Maps rows, columns, and 3x3 box constraints (units and peers) to evaluate valid state spaces.
3. **Reduction & Search:** Iteratively eliminates invalid options through constraint propagation, falling back on recursive backtracking search to resolve empty cells.

### API Endpoints

| Endpoint | Puzzle source | Notes |
| --- | --- | --- |
| `GET /getSavedBoard` | Local store (`backend/puzzles.json`) | Used by the frontend. Returns `{"board": number[][]}`. Returns HTTP 503 if the store is missing, malformed, or empty. |
| `POST /solve` | Request body `{"board": number[][]}` | Returns `{"solution": number[][]}`; HTTP 422 for a malformed or unsolvable board. |
| `GET /getBoard` | External Dosuku API | Legacy endpoint kept for compatibility. Uses a 5-second request timeout. |

The store is a JSON array of 9x9 integer grids, with `0` representing an empty cell. It currently contains 60 puzzles.

## Installation & Setup

### Prerequisites
* Python 3.x installed locally
* Node.js and npm (for the React frontend)

### Running the Backend
1. Clone the repository.
2. Install dependencies:
   ```bash
   cd backend
   pip install requests fastapi uvicorn pydantic
   ```
3. Start the server:
   ```bash
   uvicorn api:app --reload
   ```
   The API listens on `http://localhost:8000` by default.

### Refreshing the Local Puzzle Store
`backend/fetch_puzzles.py` regenerates the store from the Dosuku API. Requests have a per-request timeout and a delay between calls, so it is safe to run manually whenever you want fresh puzzles. It deduplicates boards, retries transient failures with backoff, and writes the file atomically so an interrupted run cannot corrupt it.

```bash
cd backend
python fetch_puzzles.py --count 60 --delay 0.2 --timeout 5
```

Useful flags:

* `--count` — total number of boards to save (default `60`).
* `--delay` — seconds between requests (default `0.2`).
* `--timeout` — per-request timeout in seconds (default `5`).
* `--limit` — boards per API request, 1–10 (default `10`, the API maximum).
* `--output` — where to write the JSON file (default `backend/puzzles.json`).
* `--resume` — top up an existing store instead of starting over. Progress is checkpointed after each batch, so `--resume` can continue an interrupted run.

The loader honors the `SUDOKU_PUZZLES_PATH` environment variable if you want to point the backend at a different store file.

### Running the Frontend

```bash
cd frontend
npm install
npm run dev
```

The UI runs on `http://localhost:3000` and calls the backend at `http://localhost:8000`.

### Tests

The backend test suite covers external API accessibility (opt-in), response/board shape, the saved puzzle store, the refresh CLI, and both board endpoints. It uses `pytest` and `httpx`.

```bash
python3 -m pip install -r backend/requirements-dev.txt
cd backend
python3 -m pytest             # offline suite
python3 -m pytest -m live     # additionally checks the external Dosuku API
```

Frontend checks:

```bash
cd frontend
npm run lint
npx tsc --noEmit
npm run build
```
