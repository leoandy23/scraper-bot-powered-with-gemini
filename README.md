# Scraper Bot — TRUTH Social × S&P 500 Analyzer

A Flask web application that scrapes Trump's latest post from TRUTH Social, uses Gemini AI to identify the top S&P 500 companies most positively and negatively impacted, and provides a chat interface to discuss the analysis.

## Features

- **TRUTH Social scraper** — fetches the latest post via the public Mastodon-compatible API using `curl_cffi` to bypass Cloudflare TLS fingerprinting
- **S&P 500 analysis** — automatically loads all 500 companies from Wikipedia; live prices fetched from yfinance for the companies identified by the AI
- **Gemini AI analysis** — identifies the top 3 positively and top 3 negatively affected companies with justification and impact scores
- **Chat interface** — full conversation history with context about the analysis, powered by LangChain + Gemini
- **Dual scraping modes** — manual trigger via button, or automatic polling every 30 minutes via APScheduler
- **Clean Architecture** — Domain → Infrastructure → Application → Presentation layers with SOLID principles and Design Patterns (Repository, Factory, Service Layer, Singleton, Strategy, DTO)

## Stack

| Layer | Technology |
|---|---|
| Web framework | Flask 3 + Jinja2 |
| AI / LLM | Google Gemini 2.0 Flash (`google-genai`) |
| Chat memory | LangChain 0.3 (`langchain-google-genai`) |
| TRUTH Social | `curl_cffi` (Chrome TLS impersonation) |
| Market data | `yfinance` + Wikipedia via `pandas` |
| Scheduler | APScheduler 3 |

## Setup

### 1. Clone the repository

```bash
git clone <repo-url>
cd scraper-bot
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and set your Gemini API key:

```
GEMINI_API_KEY=your_gemini_api_key_here
```

Get a free API key at [Google AI Studio](https://aistudio.google.com/).

### 5. Run the app

```bash
python run.py
```

Open your browser at [http://127.0.0.1:5000](http://127.0.0.1:5000).

## Project Structure

```
scraper-bot/
├── src/
│   ├── domain/              # Entities, interfaces, exceptions
│   ├── infrastructure/      # Scrapers, repositories, AI client
│   ├── application/         # Services, use cases
│   └── presentation/        # Flask app, routes, templates, static
├── docs/
│   └── planificacion.md     # Architecture & design decisions
├── tests/
├── run.py
├── requirements.txt
└── .env.example
```

## Notes

- No TRUTH Social account or API key required — the public API is used
- The app runs single-threaded (`threaded=False`) to ensure curl_cffi session thread safety
- The S&P 500 list is cached for the session; live prices are fetched only for the 6 identified companies
