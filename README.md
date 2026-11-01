# Klondike Solitaire — CSC200 Data Structures & Algorithms

**Student:** Ghania Majid (2025-GA-07) · **Supervisor:** Ms. Tazeem Haider

A full Klondike Solitaire game. The game logic is written from scratch with custom data structures, served by a small Flask API, and played in a React interface.

## Features
- Klondike rules: deal, legal-move validation, automatic card flipping, win detection
- Draw 1 or Draw 3, with stock recycling
- Undo / redo for every move type
- Hint system (breadth-first search over future positions)
- Score, timer, move counter, and standard Windows-style scoring
- Auto-move (click a card), auto-complete, game-over detection
- Foundation → tableau moves, reproducible deals (seed), statistics and leaderboard

## Screenshots
![Game board](docs/board.png)
![Hint highlighting](docs/hint.png)
![Statistics and leaderboard](docs/stats.png)

## Data structures (all in `backend/src/`)

| Structure | File | Where it is used |
|---|---|---|
| Array list (dynamic array) | `array_list.py` | 52-card deck; backing store for `Stack` |
| Stack (LIFO) | `stacks.py` | Foundation piles, waste pile, undo and redo history |
| Queue (FIFO, linked) | `card_queue.py` | Stock pile with recycling; BFS queue in hints |
| Linked list (with tail) | `linked_list.py` | Tableau piles: O(1) append, `split_from` / `extend` for multi-card runs |
| Hash map (chaining) | `hashmap.py` | Card → location tracking, foundations by suit, BFS visited states, statistics |
| Sorted array list | `stats.py` | Top-10 leaderboard (insertion sort) |

Algorithms: Fisher–Yates shuffle, BFS (depth 4, 1500 states, hashed visited set), state hashing, and a reachability search for game-over detection.

The `src/` package does not use Python's built-in `list`, `dict`, or `set`; it uses only fixed arrays (`[None] * n`) plus `range`, `len`, and `random` for shuffling. The Flask layer (`api/`) and the tests use normal Python.

## Project structure
```
backend/
  src/        game logic and data structures
  api/        Flask API, JSON serializer, stats storage
  tests/      65 unit tests
frontend/     React + Vite + Tailwind interface
run.bat       starts both servers (Windows)
```

## Run it
Requirements: Python 3.10+, Node 18+.

```
python -m venv venv
venv\Scripts\activate
pip install -r backend\requirements.txt
```

**One click (Windows):** double-click `run.bat`.

**Manually:**
```
cd backend
python -m api.app              # terminal 1 - API on :5000

cd frontend
npm install
npm run dev                    # terminal 2 - open http://localhost:5173
```

## Tests
```
cd backend
python -m unittest discover tests
```

## API
| Endpoint | Purpose |
|---|---|
| `GET /api/state` | Current board |
| `POST /api/new-game` | `{drawCount: 1\|3, seed?, restart?}` |
| `POST /api/draw` | Draw from stock, or recycle the waste |
| `POST /api/move` | `{from, to}` drag-and-drop move |
| `POST /api/auto-move` | Click a card: best legal destination |
| `POST /api/auto-complete` | Finish a fully revealed game |
| `POST /api/undo`, `/api/redo` | History |
| `GET /api/hint` | Suggested move |
| `POST /api/tick` | Advance the timer |
| `GET /api/stats` | Statistics and leaderboard |

## Scoring
Waste → tableau +5 · any card → foundation +10 · revealing a card +5 · foundation → tableau −15 · recycling the waste −100 (Draw 1) or −20 (Draw 3) · time bonus `700000 / seconds` on a win. The score never goes below zero.

## Limitations
- The hint is a depth-limited heuristic search, not an optimal solver.
- Game-over detection stops after 4000 explored positions and then assumes the game can continue.
- Game state lives in server memory; statistics are saved to `backend/data/stats.json`.
- Some deals are unwinnable, as in real Klondike.

## Credits
Card images: Kenney "Playing Cards Pack" (kenney.nl, CC0). Background image: ADD SOURCE.