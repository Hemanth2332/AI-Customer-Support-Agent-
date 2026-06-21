# AI Customer Support Agent

Production-style refund support system with a FastAPI backend, LangGraph agent workflow, Google Gemini orchestration, SQLite persistence, and a React admin/customer frontend.

## Project Overview

This application is designed to demonstrate an AI agent that does more than chat. It gathers customer data, retrieves orders, loads a markdown refund policy, validates eligibility through deterministic backend logic, and then explains the result to the customer.

The LLM is used as an orchestration and explanation layer. Refund approval authority remains in backend validation services.

## Architecture Diagram

```mermaid
flowchart TD
    A["Customer Chat UI"] --> B["FastAPI API"]
    C["Admin Dashboard"] --> B
    B --> D["LangGraph Workflow"]
    D --> E["Customer Tool"]
    D --> F["Order Tool"]
    D --> G["Policy Tool"]
    D --> H["Refund Validator"]
    E --> I["CustomerService / Repository"]
    F --> J["OrderService / Repository"]
    H --> K["RefundService"]
    I --> L["SQLite"]
    J --> L
    K --> L
    B --> M["WebSocket Log Stream"]
    M --> C
```

## Tech Stack

- Backend: FastAPI, LangGraph, google-genai, SQLAlchemy, Alembic, SQLite
- Frontend: React, Vite, TypeScript, TailwindCSS, React Query, React Router
- Infrastructure: Docker, Docker Compose, `uv`

## Folder Structure

```text
backend/
  app/
    agent/
    api/
    data/
    database/
    schemas/
    services/
    tools/
    utils/
    main.py
  alembic/
  Dockerfile
  pyproject.toml
frontend/
  src/
    components/
    hooks/
    pages/
    services/
    types/
  Dockerfile
docker-compose.yml
.env.example
README.md
```

## Installation

### Local backend with `uv`

```bash
cd backend
uv sync
uv run uvicorn app.main:app --reload
```

If `uv` is unavailable in your environment:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Local frontend

```bash
cd frontend
npm install
npm run dev
```

## Docker Setup

```bash
docker compose up --build
```

Frontend runs on `http://localhost:5173` and backend runs on `http://localhost:8000`.

When running through Docker Compose, the SQLite database is written directly into the local workspace at:

`backend/app/data/refund_agent.db`

## Environment Variables

Backend:

```env
GEMINI_API_KEY=
MODEL_NAME=gemini-2.5-flash
DATABASE_URL=sqlite:///./app/data/refund_agent.db
LOG_LEVEL=INFO
```

Frontend:

```env
VITE_API_URL=http://localhost:8000
```

Important:
Set `GEMINI_API_KEY` through environment variables or a `.env` file. Do not hardcode API keys in source files.

## Running the Project

1. Copy `.env.example` to `.env` if you want custom values.
2. Start the backend once so it can auto-create tables and seed mock CRM data if the database is empty.
3. Start backend and frontend locally, or run everything with Docker Compose.
4. Open the customer chat at `/`.
5. Open the admin dashboard at `/admin`.

## Database Migrations

```bash
cd backend
uv run alembic upgrade head
```

## Seeding the Database

The backend now auto-seeds on startup when the database is empty.
It also ensures a guaranteed demo-approvable order exists for testing:

- Email: `ava.nguyen@test.com`
- Order ID: `ORD-DEMO-APPROVED`

If you want to manually reset and reseed the database:

```bash
cd backend
uv run python -m app.database.seed
```

The seed script populates:

- 15 customers
- 40+ orders
- historical refunds
- varied membership levels and product types

## How the AI Agent Works

The LangGraph workflow follows this shape:

1. Analyze the user message and determine the next required action.
2. Look up the customer by email.
3. Look up the order by order ID.
4. Load the markdown refund policy.
5. Validate the refund through deterministic backend logic.
6. Issue a mock refund if approved.
7. Return a professional explanation to the customer.

## Tool Calling Workflow

Implemented tools include:

- `lookup_customer()`
- `lookup_orders()`
- `lookup_order()`
- `load_refund_policy()`
- `validate_refund()`
- `issue_refund()`
- structured agent logging

The LLM helps choose the next workflow action and draft the response, but it does not authoritatively approve or deny a refund.

## How Refund Validation Works

Validation checks are deterministic and enforced in the backend:

- 30-day refund window
- delivered orders only
- digital, gift card, and subscription products are non-refundable
- damaged orders are denied by standard policy
- max three refunds per calendar year
- already-refunded orders are denied

This implements the "holding the line" behavior defined in `.skills/holding_the_line.md`.

## Future Improvements

- Real Gemini function-calling integration for tool invocation
- Conversation persistence per browser user
- Authentication for the admin dashboard
- Postgres deployment profile
- Automated tests and CI
- Richer timeline visualization for tool execution
