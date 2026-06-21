# AI Customer Support Agent
## Project Specification (v2)

---

# Project Overview

Build a production-style AI Customer Support Agent capable of processing or denying e-commerce refund requests.

The application should simulate a real customer support platform where an AI agent reasons over customer data, validates refund eligibility against company policy, and returns a final decision.

The project should demonstrate:

- Modern AI Agent Architecture
- Tool Calling
- LLM Orchestration
- SQLite Database
- SQLAlchemy ORM
- Repository Pattern
- FastAPI Backend
- React Frontend
- Real-time Agent Logs
- Dockerized Development Environment
- Production-ready Code Structure

The goal is **NOT** to create a chatbot that memorizes refund rules.

Instead, build an AI agent that dynamically retrieves data and validates refund requests using tools.

---

# Technology Stack

## Backend

- Python 3.12+
- FastAPI
- LangGraph
- Google Gemini
- google-genai SDK
- SQLAlchemy ORM
- Alembic
- SQLite
- Pydantic
- WebSockets

## Frontend

- React
- Vite
- TypeScript
- TailwindCSS
- React Query
- React Router

## Infrastructure

- Docker
- Docker Compose

---

# High-Level Architecture

```
                    Customer
                        │
                 React Frontend
                        │
            REST API / WebSocket
                        │
──────────────────────────────────────────
                 FastAPI Backend
──────────────────────────────────────────
                        │
                 LangGraph Agent
                        │
        ┌───────────────┼────────────────┐
        │               │                │
        ▼               ▼                ▼
 Customer Tool     Order Tool      Policy Tool
        │               │                │
        ▼               ▼                ▼
 CustomerService  OrderService   PolicyService
                │
                ▼
          Repository Layer
                │
                ▼
     SQLAlchemy ORM + SQLite
                │
                ▼
           refund_agent.db
```

---

# Functional Requirements

## Customer Portal

The customer should be able to:

- Start a conversation
- Request a refund
- Provide customer information
- Ask follow-up questions
- Receive refund approval or rejection
- Receive a clear explanation

---

## Admin Dashboard

The admin dashboard should display:

- Current conversation
- Current LangGraph node
- Tool executions
- Tool outputs
- Agent reasoning logs
- Decision status
- Retry attempts
- Errors
- Execution timeline

Updates should occur in real time using WebSockets.

---

# Database

Use SQLite for development.

Database file:

```
refund_agent.db
```

Use SQLAlchemy ORM.

Use Alembic for migrations.

---

# Database Schema

## customers

| Column | Type |
|----------|------|
| id | Integer |
| customer_id | String |
| full_name | String |
| email | String |
| phone | String |
| membership_level | String |
| created_at | DateTime |

---

## orders

| Column | Type |
|----------|------|
| id | Integer |
| order_id | String |
| customer_id | Foreign Key |
| product_name | String |
| product_type | String |
| quantity | Integer |
| price | Float |
| purchase_date | Date |
| delivery_date | Date |
| order_status | String |
| damaged | Boolean |
| refunded | Boolean |

---

## refunds

| Column | Type |
|----------|------|
| id | Integer |
| refund_id | String |
| order_id | Foreign Key |
| customer_id | Foreign Key |
| status | String |
| reason | Text |
| processed_at | DateTime |

---

## conversations

| Column | Type |
|----------|------|
| id | Integer |
| session_id | String |
| customer_id | Foreign Key |
| role | String |
| message | Text |
| timestamp | DateTime |

---

## agent_logs

| Column | Type |
|----------|------|
| id | Integer |
| session_id | String |
| step | String |
| tool_name | String |
| status | String |
| details | Text |
| timestamp | DateTime |

This table powers the Admin Dashboard.

---

# Database Seed

Create a database seeding script.

```
python seed.py
```

Populate:

- 15 customers
- 40–50 orders
- refund history
- memberships

Use realistic fake data.

---

# Refund Policy

Store as Markdown.

```
backend/app/data/refund_policy.md
```

Example rules:

- Refund within 30 days
- Product must not be damaged
- Digital products cannot be refunded
- Gift cards are non-refundable
- Maximum 3 refunds per calendar year
- Delivered orders only
- Subscription products are non-refundable

Do NOT hardcode these inside prompts.

---

# LLM

Provider:

Google Gemini

SDK:

google-genai

Example model:

```
gemini-2.5-flash
```

The LLM is responsible for:

- Understanding user intent
- Deciding which tool to call
- Explaining decisions
- Asking clarifying questions

The LLM should **not** invent customer information.

---

# Agent Framework

Use LangGraph.

The workflow should resemble:

```
User Message

↓

Analyze Request

↓

Need Customer?

↓

Lookup Customer Tool

↓

Need Order?

↓

Lookup Order Tool

↓

Need Refund Policy?

↓

Load Policy Tool

↓

Validate Rules

↓

Approve / Reject

↓

Respond
```

---

# Required Tools

## lookup_customer()

Returns customer profile.

---

## lookup_orders()

Returns customer orders.

---

## lookup_order()

Returns a specific order.

---

## load_refund_policy()

Loads the Markdown policy.

---

## validate_refund()

Determines eligibility using:

- customer
- order
- refund policy

Returns structured validation results.

---

## issue_refund()

Mock refund processing.

Updates database.

---

## create_agent_log()

Stores every reasoning step.

---

# Business Logic

Business rules should be deterministic.

The LLM should orchestrate the workflow but should **not** decide refund eligibility independently.

Validation should be performed by backend services using customer data and the refund policy.

---

# Backend

Framework:

FastAPI

Responsibilities:

- API endpoints
- LangGraph execution
- Database access
- Tool execution
- Logging
- WebSocket streaming

---

# API Endpoints

```
POST /chat

POST /refund

GET /customers

GET /orders

GET /health
```

---

# WebSocket

```
/ws/logs
```

Used to stream reasoning logs to the Admin Dashboard.

---

# Services

```
CustomerService

OrderService

RefundService

PolicyService

LoggingService

ConversationService
```

Services contain business logic.

---

# Repository Layer

Repositories should isolate database access.

Example:

```
CustomerRepository

OrderRepository

RefundRepository

ConversationRepository

AgentLogRepository
```

Repositories should only perform CRUD operations.

---

# Frontend

Framework:

React + Vite

Pages:

- Customer Chat
- Admin Dashboard

---

# Customer Chat

Features:

- Chat interface
- Auto scrolling
- Typing indicator
- Streaming responses
- Message history

---

# Admin Dashboard

Display:

- Conversation
- Current LangGraph node
- Tool calls
- Tool outputs
- Decision
- Logs
- Errors
- Retry attempts

---

# Logging

Every significant event should generate a log.

Example:

```
Customer request received

↓

Lookup Customer

↓

Customer Found

↓

Lookup Orders

↓

Order Selected

↓

Policy Loaded

↓

Validation Started

↓

Refund Approved

↓

Response Sent
```

Logs should:

- be saved to SQLite
- be streamed via WebSockets

---

# Project Structure

```
ai-refund-agent/

│

├── backend/
│
│   ├── app/
│   │
│   ├── agent/
│   │
│   ├── api/
│   │
│   ├── database/
│   │   ├── models.py
│   │   ├── session.py
│   │   ├── migrations/
│   │   ├── repositories/
│   │   └── seed.py
│   │
│   ├── services/
│   │
│   ├── tools/
│   │
│   ├── data/
│   │   └── refund_policy.md
│   │
│   ├── schemas/
│   │
│   ├── utils/
│   │
│   └── main.py
│
│   Dockerfile
│
│   requirements.txt
│
├── frontend/
│
│   src/
│
│   components/
│
│   pages/
│
│   hooks/
│
│   services/
│
│   App.tsx
│
│   Dockerfile
│
├── docker-compose.yml
│
├── .env.example
│
├── README.md
│
└── docs/
```

---

# Docker

Everything must run through Docker Compose.

```
docker compose up --build
```

Containers:

- frontend
- backend

Persist SQLite using a Docker volume.

---

# Environment Variables

Backend

```
GEMINI_API_KEY=

MODEL_NAME=gemini-2.5-flash

DATABASE_URL=sqlite:///./data/refund_agent.db

LOG_LEVEL=INFO
```

Frontend

```
VITE_API_URL=http://localhost:8000
```

---

# Docker Compose

Requirements:

- Backend container
- Frontend container
- Shared bridge network
- Persistent SQLite volume
- Development hot reload

---

# Development Guidelines

Backend

- Modular
- Typed
- Repository Pattern
- Service Layer
- Dependency Injection where practical
- No SQL inside API routes

Frontend

- Functional Components
- Hooks
- API abstraction
- Component reuse
- Responsive UI

General

- Clean Architecture
- Small focused modules
- Logging
- Error handling
- Easy future migration to PostgreSQL

---

# Stretch Goals

If time permits:

- Voice interaction
- Authentication
- SQLite → PostgreSQL migration
- Conversation history
- Docker production profile
- GitHub Actions
- Unit Tests
- Integration Tests

---

# Deliverables

The repository should contain:

- FastAPI backend
- React frontend
- LangGraph agent
- Google Gemini integration
- SQLite database
- SQLAlchemy models
- Alembic migrations
- Docker setup
- Admin dashboard
- Customer chat
- Agent logs
- README

---

# README

Include:

- Project Overview
- Architecture Diagram
- Tech Stack
- Folder Structure
- Installation
- Docker Setup
- Environment Variables
- Running the Project
- Database Migrations
- Seeding the Database
- How the AI Agent Works
- Tool Calling Workflow
- Future Improvements

---

# Milestones

## Milestone 1

- Project setup
- Docker
- FastAPI
- React

---

## Milestone 2

- SQLite
- SQLAlchemy
- Alembic
- Database models
- Seed data

---

## Milestone 3

- LangGraph
- Gemini integration
- Tool calling

---

## Milestone 4

- Customer Chat
- Streaming responses

---

## Milestone 5

- Admin Dashboard
- Live logs

---

## Milestone 6

- Testing
- Documentation
- Docker polish

---

# Success Criteria

A successful implementation should demonstrate the following flow:

Customer requests a refund

↓

Agent identifies the customer

↓

Agent retrieves order details

↓

Agent loads refund policy

↓

Backend validates refund eligibility

↓

Agent explains the outcome

↓

Decision is recorded in the database

↓

Reasoning logs are streamed to the Admin Dashboard

The architecture should be modular, extensible, and structured so that replacing SQLite with PostgreSQL in the future requires minimal code changes.