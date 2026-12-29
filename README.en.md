🇧🇷 [Português](README.md) · 🇺🇸 **English**

# 💰 Personal Finance Organizer

Web system for personal finance tracking, with login, dashboard, chart and transaction management. Published on Railway with automatic deploys on every push to the `main` branch.

**▶️ [Try the live demo](https://organizacao-financeira-production-a213b18f.up.railway.app)**

On the login screen, click **"Só quero conhecer: entrar na conta demo"** ("Just looking around: enter the demo account", user `demo`, password `demo123`). The demo uses fictional data, lets you create and delete transactions, and is restored on every login. Since the free plan sleeps without traffic, the first load may take a few seconds.

![Dashboard screen on the demo account](docs/screenshot.png)

## Features

- Login with cookie session; passwords stored only as hashes
- Public demo account with fictional data, isolated from the personal account
- Dashboard with balance, total income and total expenses
- Income × expenses chart (Chart.js)
- Create, list and delete transactions, with backend validation
- Data isolated per user: each account only sees and changes its own transactions

## Tech stack

- **Backend:** Python + Flask, served in production with gunicorn
- **Database:** SQLite on a persistent volume
- **Frontend:** HTML5, CSS3 and vanilla JavaScript (no framework), served by Flask itself
- **Charts:** Chart.js via CDN
- **Deploy:** Railway, from GitHub
- **Tests:** `unittest` with Flask's test client

## Project structure

```
organizacao-financeira/
├── backend/
│   ├── app.py          # Flask API, authentication and routes
│   └── database.py     # SQLite access (users and transactions)
├── frontend/
│   ├── index.html      # Login screen and dashboard
│   ├── style.css       # Styles (CSS variables)
│   └── script.js       # Screen logic and API calls
├── tests/
│   └── test_api.py     # Automated API tests
├── docs/
│   └── screenshot.png  # Screenshot used in this README
├── requirements.txt    # Python dependencies
└── railpack.json       # Railway start command
```

## Running locally

Requirement: Python 3.10 or newer.

```powershell
git clone https://github.com/G-abrielmelo/organizacao-financeira.git
cd organizacao-financeira
python -m venv venv
venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
cd backend
python app.py
```

Open http://localhost:5000 and enter through the demo account. To create the local personal account, set the `ADMIN_USERNAME` and `ADMIN_PASSWORD_HASH` environment variables (hash generated with `werkzeug.security.generate_password_hash`) before starting the server.

## Tests

```powershell
python -m unittest discover tests -v
```

There are 9 tests covering creation, listing, removal, summary, input validation, protected routes without login (401), wrong password, isolation between users and demo restoration on every login. They use a temporary SQLite database and never touch real data.

## API

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/login` | Checks user and password and opens the session |
| POST | `/api/logout` | Ends the session |
| GET | `/api/me` | Returns the logged-in user (401 if none) |
| GET | `/api/transacoes` | Lists the logged-in user's transactions |
| POST | `/api/transacoes` | Creates a transaction |
| DELETE | `/api/transacoes/<id>` | Removes a transaction of the logged-in user |
| GET | `/api/resumo` | Returns the user's balance, income and expenses |

All transaction and summary routes require login and filter by the session's `usuario_id`.

## Technical decisions

- **One service only:** Flask serves the frontend and the API from the same address, so the session cookie works without cross-origin juggling.
- **Isolation in the database, not on screen:** every query filters by `usuario_id`, and delete requires `id` and `usuario_id` together. The demo cannot see or delete personal account data, even knowing a transaction's id.
- **Secrets out of the code:** `SECRET_KEY`, the owner's username and password hash and the database path come from environment variables. In production, SQLite lives on a Railway persistent volume (`/data`), so data survives redeploys.
- **Demo restored on every login:** entering the demo account wipes its transactions and reinserts the examples. Every visitor finds the demo in the same state, regardless of what the previous one did. The accepted cost is that two simultaneous demo visitors interfere with each other.
- **Backend validation:** description, positive amount, type, category and date in `YYYY-MM-DD` format are checked in the API, not only in the form.

## What I learned

- Splitting the API (`app.py`) from database access (`database.py`) keeps the code organized and easy to test.
- Password hashing and cookie sessions are the authentication basics every login system needs, and they can be implemented without an auth framework.
- Publishing changes the game: production asks for a real server (gunicorn), debug off, secrets in environment variables and a database on persistent storage.
- Tests with a temporary database validate business rules and security without touching real data.

## License

Educational project, free to use for study.

---

**Built by Gabriel Pereira de Melo with Flask + Vanilla JS** 🚀
