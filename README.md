# AI-Powered Sales Intelligence Assistant

Upload sales orders as CSV, store them in PostgreSQL, explore an interactive dashboard,
forecast next month's revenue, and get AI-written business insights (Gemini or OpenAI).

**Stack:** React (Vite) + Recharts | FastAPI + SQLAlchemy | PostgreSQL (SQLite supported) | pandas + numpy

## Features
- CSV upload with validation, cleaning and de-duplication by `order_id`
- KPIs: total revenue, orders, customers, average order value
- Top customers and best-selling products (with revenue share), fast-moving products by units
- Month-over-month growth (latest month vs the previous month)
- Next-month revenue forecast with a likely range
- AI summary and recommendations, with a rule-based fallback if no API key is set

## Project structure
```
sales-intelligence-assistant/
  backend/
    app/
      main.py            FastAPI app, CORS, router registration
      config.py          Environment settings
      database.py        Engine, session, Base
      models.py          SQLAlchemy models (customers, products, orders)
      schemas.py         Pydantic response models
      routers/           upload.py, analytics.py  (thin HTTP layer)
      services/          csv_service, analytics_service, forecast_service, ai_service (business logic)
    requirements.txt, .env.example
  frontend/              React app (components: Upload, KPIs, Chart, Tables, Forecast, Insights)
  database/schema.sql    PostgreSQL schema
  sample_data/sales_sample.csv
```

## Architecture
```
React UI  --HTTP/JSON-->  FastAPI routers  -->  services  -->  PostgreSQL
                                                  |-> forecast (numpy)
                                                  |-> ai_service -> Gemini / OpenAI
```
Routers only handle HTTP; all logic lives in `services/`, so it is easy to test and replace.

## Database design
Normalised into three tables: `customers`, `products`, `orders` (orders reference both).
`orders.order_month` (`YYYY-MM`) is stored at insert time so monthly grouping is a fast, indexed,
database-independent query (works the same on PostgreSQL and SQLite). `order_id` is unique, which
makes re-uploading the same file safe. Money uses `NUMERIC(12,2)`. See `database/schema.sql`.

## CSV format
| column | required | example |
|---|---|---|
| order_id | yes | ORD-1001 |
| order_date | yes | 2026-04-01 |
| customer_name | yes | Malabar Traders |
| product_name | yes | USB-C Hub |
| category | no | Electronics |
| quantity | yes | 5 |
| unit_price | yes | 1299 |

`total_amount = quantity x unit_price` is calculated by the backend. Rows with missing values,
quantity <= 0, unparsable dates, or an already-existing `order_id` are skipped and reported.

## API
| Method | Endpoint | Description |
|---|---|---|
| POST | /api/upload | Upload CSV (multipart field `file`) |
| GET | /api/dashboard | KPIs, growth, top customers/products, monthly revenue |
| GET | /api/forecast | Next-month revenue forecast |
| POST | /api/insights | AI summary and recommendations |
| DELETE | /api/data | Delete all data |
| GET | /api/health | Health check |

Interactive docs: http://localhost:8000/docs

## Forecasting approach
A linear regression (`numpy.polyfit`) is fitted on monthly revenue; the next point on the trend line
is the prediction, with +/- 1 standard error as the likely range, and R-squared reported. It needs at
least 3 months of data. It is simple, explainable and stable on small datasets. Limitations: it ignores
seasonality, and a partial latest month lowers the forecast. Possible upgrades: Holt-Winters or Prophet
once 24+ months of data exist.

## AI integration
`AI_PROVIDER` in `backend/.env` selects `gemini`, `openai` or `mock`. The backend sends only aggregated
figures (not raw rows) to the LLM with a strict prompt ("use only this data"). If the key is missing or the
call fails, a rule-based summary is returned so the UI never breaks. Model names are configurable
(`GEMINI_MODEL`, `OPENAI_MODEL`) because providers retire models over time.

## Setup (Windows Command Prompt)

### 1. Database (PostgreSQL)
```
psql -U postgres -c "CREATE DATABASE sales_db;"
```
Tables are created automatically when the backend starts. To create them manually:
`psql -U postgres -d sales_db -f database\schema.sql`

Prefer no install? Use SQLite: set `DATABASE_URL=sqlite:///./sales.db` in `backend\.env`.

### 2. Backend
```
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
notepad .env
uvicorn app.main:app --reload --port 8000
```
Edit `.env`: set your PostgreSQL password in `DATABASE_URL`, and optionally `AI_PROVIDER` + API key.

### 3. Frontend (new Command Prompt window)
```
cd frontend
npm install
npm run dev
```
Open http://localhost:5173, upload `sample_data\sales_sample.csv`, then click **Generate AI Insights**.

## Design decisions and possible improvements
- Aggregation is done in SQL, not in Python, so it scales with the data.
- Upload is append-only and idempotent; a replace-all mode could be added.
- Future work: authentication, Alembic migrations, date-range filters, automated tests, Docker Compose.
