# AI Customer Support Agent
## Project Specification

---

# Overview

Build a production-style AI Customer Support Agent capable of processing or denying e-commerce refund requests based on customer information and a strict refund policy.

The objective is NOT to build a chatbot that simply answers questions.

Instead, the objective is to build an **LLM Agent** capable of reasoning over customer data by calling tools, validating refund rules, and making deterministic decisions.

The project should demonstrate:

- Modern LLM Agent Architecture
- Tool Calling
- Retrieval from structured data
- Production-ready backend
- Modern frontend
- Dockerized deployment
- Clean repository architecture
- Logging & observability

---

# Functional Requirements

The system must contain:

## Customer Interface

A customer should be able to:

- Open the application
- Start a conversation
- Request a refund
- Provide required information
- Receive a final refund decision
- Receive the reason for approval or denial

Example conversation:

Customer

> I'd like a refund.

Agent

> Certainly. Could you provide your email address?

Customer

> john@test.com

Agent

> Your refund has been approved because your purchase falls within the 30-day refund period.

---

## Admin Dashboard

The application must include an admin dashboard displaying:

- Current conversation
- Tool calls
- Agent reasoning
- Current workflow step
- Decision
- Errors (if any)
- Retry attempts (if any)

The dashboard should update in real time.

---

# Mock CRM

Create mock CRM data containing approximately 15 customers.

Each customer should include:

- customer_id
- full_name
- email
- phone
- membership_level
- order_history
- refund_history

Each order should contain:

- order_id
- product_name
- product_type
- purchase_date
- delivery_date
- order_status
- price
- quantity
- damaged
- refunded

---

# Refund Policy

Store the refund policy as Markdown.

Example sections:

- Refund within 30 days
- Product cannot be damaged
- Digital products are non-refundable
- Gift cards are non-refundable
- Maximum three refunds per calendar year
- Orders marked Delivered are eligible
- Pending shipments cannot be refunded

The policy should NOT be hardcoded inside prompts.

The agent should retrieve and reference this policy when making decisions.

---

# LLM

Use:

Google Gemini

Python SDK:

google-genai

The LLM should act only as the reasoning engine.

Business logic should be enforced through tools and policy validation rather than relying solely on model responses.

---

# Agent Framework

Preferred:

LangGraph

The agent should execute a tool-calling workflow.

Typical flow:

User Request

↓

Understand Intent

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

Policy Tool

↓

Evaluate Rules

↓

Approve or Reject

↓

Return Response

---

# Required Tools

Implement tools similar to:

lookup_customer()

Returns customer information.

lookup_order()

Returns order details.

load_refund_policy()

Loads the markdown policy.

validate_refund()

Determines eligibility.

issue_refund()

Mock update.

record_reasoning_step()

Writes reasoning logs.

The agent should dynamically call tools rather than manually chaining them.

---

# Backend

Framework:

FastAPI

Responsibilities:

- Chat endpoint
- WebSocket endpoint
- LangGraph integration
- Tool execution
- Logging
- Error handling

Suggested API:

POST /chat

POST /refund

GET /customers

GET /orders

GET /health

WebSocket:

/ws/logs

---

# Frontend

Framework:

React

Recommended:

Vite

Styling:

TailwindCSS

Pages:

Customer Chat

Admin Dashboard

Optional:

Landing Page

---

# Customer Chat

Features:

- Chat interface
- Typing indicator
- Streaming responses (preferred)
- Conversation history
- Loading indicator

---

# Admin Dashboard

Display:

Conversation

Current LangGraph node

Executed tools

Tool outputs

Decision

Logs

Errors

Retries

Execution timeline

---

# Logging

Every major action should produce logs.

Example:

User Request Received

↓

Lookup Customer

↓

Customer Found

↓

Lookup Order

↓

Order Found

↓

Policy Loaded

↓

Rule Validation

↓

Refund Approved

Logs should be visible inside the admin dashboard.

---

# Project Architecture

                 Customer

                    │

              React Frontend

                    │

          HTTP / WebSocket

                    │

────────────────────────────────────

              FastAPI Backend

────────────────────────────────────

                    │

               LangGraph Agent

                    │

      ┌─────────────┼──────────────┐

      │             │              │

      ▼             ▼              ▼

 Customer Tool   Order Tool   Policy Tool

      │             │              │

      └─────────────┼──────────────┘

                    ▼

            Refund Validator

                    ▼

            Refund Decision

                    │

      ┌─────────────┴─────────────┐

      ▼                           ▼

 Customer Response         Admin Logs

---

# Folder Structure

```
ai-refund-agent/

    backend/

        app/

            agent/

            api/

            tools/

            services/

            models/

            schemas/

            utils/

            data/

                crm.json

                refund_policy.md

            main.py

        requirements.txt

        Dockerfile

    frontend/

        src/

            components/

            pages/

            hooks/

            services/

            App.tsx

        package.json

        Dockerfile

    docker-compose.yml

    .env.example

    README.md
```

---

# Docker

Everything should run using Docker.

Containers:

frontend

backend

Optional:

nginx

The application should be started with:

docker compose up --build

No manual setup should be required.

---

# Environment Variables

Backend

```
GEMINI_API_KEY=

MODEL_NAME=gemini-2.5-flash

LOG_LEVEL=INFO
```

Frontend

```
VITE_API_URL=http://localhost:8000
```

---

# Docker Compose

The compose file should include:

Backend

Frontend

Shared network

Persistent logs (optional)

Hot reload during development if practical

---

# Coding Guidelines

Backend

- Python 3.12+
- Type hints
- Pydantic
- Modular architecture
- Small focused services
- No business logic inside routes

Frontend

- React
- Functional Components
- Hooks
- Component separation
- API abstraction

General

- Clean code
- SOLID principles where practical
- Consistent formatting
- Meaningful logging
- Error handling
- Easy to extend

---

# Stretch Goals

If time permits:

Voice support

Google Speech

OpenAI Realtime

ElevenLabs

Conversation persistence

SQLite

Authentication

Admin login

Conversation history

Analytics dashboard

Docker production profile

CI/CD

GitHub Actions

Tests

Pytest

React Testing Library

---

# Deliverables

The repository should include:

- Complete source code
- README
- Docker support
- Mock CRM
- Refund policy
- LangGraph agent
- Google Gemini integration
- Admin dashboard
- Customer chat
- Logging
- Example screenshots (optional)

---

# README Requirements

Include:

Project Overview

Architecture Diagram

Installation

Docker Instructions

Environment Variables

Project Structure

How the Agent Works

How Tool Calling Works

How Refund Validation Works

Future Improvements

---

# Milestones

## Milestone 1

Project setup

Docker

FastAPI

React

Gemini integration

---

## Milestone 2

Mock CRM

Refund policy

Tools

---

## Milestone 3

LangGraph workflow

Reasoning

Tool execution

---

## Milestone 4

Customer chat

Streaming responses

---

## Milestone 5

Admin dashboard

Live logs

---

## Milestone 6

Testing

README

Deployment

---

# Success Criteria

A successful implementation should allow the following workflow:

Customer requests a refund

↓

Agent identifies customer

↓

Agent retrieves order

↓

Agent loads refund policy

↓

Agent validates policy

↓

Agent approves or rejects refund

↓

Agent explains the decision

↓

Admin dashboard displays every reasoning step and tool execution in real time

---

# Notes for Implementation

- Keep the system modular and extensible.
- Avoid hardcoding business logic into prompts whenever possible.
- Prefer deterministic validation through tools over relying on LLM reasoning.
- The LLM should orchestrate decisions, while the tools provide authoritative data.
- Stream reasoning events to the admin dashboard using WebSockets or Server-Sent Events (SSE).
- Design the project to resemble a production-ready, containerized application suitable for demonstration in a technical interview.
