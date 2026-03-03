# Planificación: Trump TRUTH Social Analyzer

**Fecha:** 2026-03-03
**Estado:** Aprobado — listo para implementación

---

## Resumen General

Sistema que obtiene automáticamente el último post de Donald Trump en TRUTH Social, analiza cuáles son las empresas del S&P 500 más afectadas (positiva y negativamente) usando Gemini, y expone los resultados a través de una UI web Flask con chat interactivo con memoria de conversación.

```
[APScheduler / Trigger manual]
          ↓
[TRUTH Social Scraper] → [SP500 Repository (auto Wikipedia + yfinance)]
          ↓                              ↓
          └──────────────────────────────┘
                         ↓
               [Analysis Service (Gemini)]
                         ↓
              [Flask Presentation Layer]
                         ↓
              [Chat Service (LangChain)]
```

---

## Decisiones Confirmadas

| Decisión | Elección |
|---|---|
| Framework web | **Flask** |
| Despliegue | Solo local / desarrollo |
| IA | **Gemini API** (`google-generativeai`) |
| Chat memory | **LangChain** (`langchain-google-genai`) — historial completo por sesión |
| S&P 500 — fuente | Auto-fetch desde Wikipedia via `pandas.read_html` + precios via `yfinance` |
| S&P 500 — detalle | Nombre, ticker, sector, precio actual, variación %, justificación, sentimiento |
| Scraping mode | Dual: manual (endpoint Flask) + automático (APScheduler background) |
| Entorno Python | **Virtual environment** (`venv`) |
| Calidad de código | SOLID + Design Patterns + Clean Code + Type Hints |

---

## Stack Tecnológico

| Componente | Tecnología | Rol |
|---|---|---|
| Web framework | `flask` | Servidor HTTP, rutas, templates |
| Templates | `Jinja2` (incluido en Flask) | Renderizado HTML |
| HTTP client | `requests` | Llamadas a TRUTH Social Mastodon API |
| IA / análisis | `google-generativeai` | Análisis de impacto S&P 500 |
| Chat memory | `langchain`, `langchain-google-genai` | Historial de conversación |
| S&P 500 list | `pandas` | Auto-fetch desde Wikipedia |
| Precios de bolsa | `yfinance` | Precio actual, variación %, sector |
| Scheduler | `APScheduler` | Scraping automático en background |
| Variables de entorno | `python-dotenv` | Carga del `.env` |
| Entorno aislado | `venv` (Python built-in) | Dependencias aisladas del sistema |

---

## Principios y Buenas Prácticas

### SOLID

| Principio | Aplicación en el proyecto |
|---|---|
| **S** — Single Responsibility | Cada clase tiene una única razón de cambio. `TruthSocialScraper` solo obtiene posts. `GeminiAnalyzer` solo analiza. `SP500Repository` solo provee datos de empresas. |
| **O** — Open/Closed | Los servicios dependen de interfaces abstractas (ABCs). Se puede cambiar Gemini por otro LLM sin tocar la lógica de negocio. |
| **L** — Liskov Substitution | Las implementaciones concretas pueden reemplazar sus interfaces sin alterar el comportamiento esperado. |
| **I** — Interface Segregation | Interfaces pequeñas y específicas: `IPostScraper`, `ICompanyRepository`, `IAnalyzer`, `IChatMemory`. |
| **D** — Dependency Inversion | Los servicios reciben sus dependencias por inyección, no las instancian internamente. |

### Design Patterns

| Patrón | Uso |
|---|---|
| **Repository** | `SP500Repository`, `TruthPostRepository` — abstraen el acceso a datos externos |
| **Service Layer** | `AnalysisService`, `ChatService`, `SchedulerService` — encapsulan lógica de negocio |
| **Factory** | `GeminiClientFactory` — centraliza la creación y configuración del cliente de IA |
| **Strategy** | `IAnalyzer` — permite intercambiar el motor de análisis (Gemini, OpenAI, etc.) |
| **Singleton** | `SchedulerService` — una única instancia del scheduler en la app |
| **DTO (Data Transfer Object)** | `TruthPost`, `CompanyAnalysis`, `AnalysisResult` — entidades inmutables entre capas |

### Clean Code

- **Type hints** en todas las funciones y métodos
- **Docstrings** en clases y métodos públicos
- Nombres descriptivos, sin abreviaciones crípticas
- Funciones pequeñas con un único propósito
- Sin magic strings — constantes en `config.py` o `constants.py`
- Manejo de errores explícito con excepciones personalizadas

---

## Arquitectura de Archivos

```
scraper-bot/
│
├── venv/                                # Entorno virtual Python (no committed)
│
├── src/                                 # Todo el código fuente
│   │
│   ├── domain/                          # Capa de dominio — entidades e interfaces
│   │   ├── __init__.py
│   │   ├── entities/
│   │   │   ├── __init__.py
│   │   │   ├── truth_post.py            # Entidad: post de Trump (dataclass)
│   │   │   ├── company.py               # Entidad: empresa S&P 500 (dataclass)
│   │   │   └── analysis_result.py       # Entidad: resultado del análisis (dataclass)
│   │   └── interfaces/
│   │       ├── __init__.py
│   │       ├── i_post_scraper.py        # ABC: IPostScraper
│   │       ├── i_company_repository.py  # ABC: ICompanyRepository
│   │       └── i_analyzer.py            # ABC: IAnalyzer
│   │
│   ├── infrastructure/                  # Capa de infraestructura — implementaciones externas
│   │   ├── __init__.py
│   │   ├── scrapers/
│   │   │   ├── __init__.py
│   │   │   └── truth_social_scraper.py  # Implementa IPostScraper via Mastodon API
│   │   ├── repositories/
│   │   │   ├── __init__.py
│   │   │   └── sp500_repository.py      # Implementa ICompanyRepository (Wikipedia + yfinance)
│   │   └── ai/
│   │       ├── __init__.py
│   │       ├── gemini_client_factory.py # Factory: crea y configura el cliente Gemini
│   │       └── gemini_analyzer.py       # Implementa IAnalyzer usando Gemini
│   │
│   ├── application/                     # Capa de aplicación — casos de uso y servicios
│   │   ├── __init__.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── analysis_service.py      # Orquesta scraping + SP500 + análisis
│   │   │   ├── chat_service.py          # Gestiona sesión de chat con LangChain
│   │   │   └── scheduler_service.py     # Singleton: APScheduler, polling automático
│   │   └── use_cases/
│   │       ├── __init__.py
│   │       ├── analyze_latest_post.py   # Caso de uso: analizar último post
│   │       └── chat_with_analysis.py    # Caso de uso: responder pregunta en el chat
│   │
│   └── presentation/                    # Capa de presentación — Flask
│       ├── __init__.py
│       ├── app.py                       # Flask app factory
│       ├── config.py                    # Configuración de la app (env vars, constantes)
│       ├── routes/
│       │   ├── __init__.py
│       │   ├── dashboard.py             # GET / — renderiza análisis actual
│       │   ├── analysis.py              # POST /analyze — dispara análisis manual
│       │   └── chat.py                  # POST /chat — envía mensaje al chat
│       ├── templates/
│       │   ├── base.html                # Layout base
│       │   ├── index.html               # Dashboard principal
│       │   └── partials/
│       │       ├── post_card.html       # Card con el post de Trump
│       │       ├── company_card.html    # Card de empresa afectada
│       │       └── chat_window.html     # Ventana de chat
│       └── static/
│           ├── css/
│           │   └── main.css
│           └── js/
│               └── chat.js              # Lógica de chat (fetch + render)
│
├── tests/                               # Tests unitarios e integración
│   ├── __init__.py
│   ├── unit/
│   │   ├── test_truth_social_scraper.py
│   │   ├── test_sp500_repository.py
│   │   └── test_analysis_service.py
│   └── integration/
│       └── test_full_pipeline.py
│
├── docs/
│   └── planificacion.md                 # Este documento
│
├── .env                                 # Variables de entorno (no committed)
├── .gitignore
├── requirements.txt                     # Dependencias del proyecto
└── run.py                               # Entry point: arranca Flask + Scheduler
```

---

## Flujo de Datos Completo

```
ARRANQUE (run.py)
  → Flask app factory (app.py)
  → SchedulerService.start() — inicia polling automático cada N minutos

SCRAPING (manual o automático)
  → AnalyzeLatestPostUseCase.execute()
      → TruthSocialScraper.get_latest_post()       # Mastodon API → TruthPost
      → SP500Repository.get_all_companies()         # Wikipedia → lista Company[]
      → GeminiAnalyzer.analyze(post, companies)     # Gemini → AnalysisResult
      → Guarda resultado en memoria de la app

PRESENTACIÓN
  → GET / → Dashboard renderiza el último AnalysisResult
  → POST /analyze → dispara AnalyzeLatestPostUseCase manualmente

CHAT
  → POST /chat {message}
      → ChatWithAnalysisUseCase.execute(message, context)
          → ChatService.send(message)               # LangChain + historial
          → Gemini responde con contexto del análisis
      → Devuelve respuesta JSON al frontend (JS fetch)
```

---

## S&P 500 — Obtención Automática

Sin intervención manual. Flujo automático en `SP500Repository`:

```
pandas.read_html("https://en.wikipedia.org/wiki/List_of_S%26P_500_companies")
  → DataFrame con Symbol, Security, GICS Sector, etc.
  → Para las empresas identificadas por Gemini:
      yfinance.Ticker(symbol).info → precio actual, variación %, market cap
```

---

## Dependencias (`requirements.txt`)

```
flask>=3.0
requests>=2.31
google-generativeai>=0.8
langchain>=0.3
langchain-google-genai>=2.0
pandas>=2.2
yfinance>=0.2
APScheduler>=3.10
python-dotenv>=1.0
lxml>=5.0          # requerido por pandas.read_html
```

---

## Entorno Virtual

```bash
# Crear entorno
python -m venv venv

# Activar (Windows)
venv\Scripts\activate

# Activar (Unix/Mac)
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```
