# SNIP — URL Shortener

A full-stack URL shortener web app built with **Python (Flask)** and **SQLite**.  
Paste a long URL → get a short one → track click counts in real time.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![Flask](https://img.shields.io/badge/Flask-3.0-black?logo=flask)
![SQLite](https://img.shields.io/badge/SQLite-embedded-blue?logo=sqlite)

---

## Features

- Shorten any URL to a 6-character code
- Track click counts per link
- View the 20 most recently created links
- REST API (`/api/shorten`, `/api/stats`)
- SQLite — zero external database needed

---

## Quick Start

```bash
# 1. Clone the repo
git clone https://github.com/<your-username>/url-shortener.git
cd url-shortener

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
python app.py
```

Open your browser at **http://127.0.0.1:5000**

---

## API Reference

### `POST /api/shorten`
Shorten a URL.

**Request body**
```json
{ "url": "https://example.com/very/long/path" }
```

**Response**
```json
{
  "short_url": "http://localhost:5000/aB3xYz",
  "code": "aB3xYz",
  "original": "https://example.com/very/long/path"
}
```

### `GET /api/stats`
Returns the 20 most recently created links with click counts.

### `GET /<code>`
Redirects to the original URL and increments the click counter.

---

## Project Structure

```
url-shortener/
├── app.py            # Flask app & routes
├── requirements.txt  # Dependencies
├── templates/
│   └── index.html    # Frontend UI
└── urls.db           # SQLite database (auto-created on first run)
```

---

## Tech Stack

| Layer    | Technology        |
|----------|-------------------|
| Backend  | Python / Flask    |
| Database | SQLite (built-in) |
| Frontend | HTML, CSS, JS     |

---

