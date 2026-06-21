# AI Refund Agent Architecture Guide

This document is intended for demo narration. It explains how the application is structured, how a refund request moves through the system, where the LLM is used, and where deterministic backend enforcement takes over.

## 1. System Goal

The application is not designed as a generic chatbot.

Its main goal is to process e-commerce refund requests through a controlled workflow:

- gather customer information
- identify the relevant order
- load refund policy rules
- validate eligibility in backend code
- return an approval or denial
- stream reasoning and tool activity to the admin interface

The most important principle is that the LLM does not have final authority over refund eligibility. The backend validation layer is the source of truth.

## 2. High-Level Architecture

```mermaid
flowchart TD
    A["Customer Chat UI"] --> B["FastAPI Backend"]
    C["Admin Dashboard"] --> B
    B --> D["LangGraph Refund Workflow"]
    D --> E["lookup_customer"]
    D --> F["lookup_order"]
    D --> G["load_refund_policy"]
    D --> H["validate_refund"]
    D --> I["issue_refund"]
    E --> J["CustomerService"]
    F --> K["OrderService"]
    G --> L["PolicyService"]
    H --> M["RefundService"]
    I --> M
    J --> N["Repositories"]
    K --> N
    M --> N
    N --> O["SQLite Database"]
    B --> P["WebSocket Log Stream"]
    P --> C
```

## 3. Main Layers

### Frontend

The frontend is a React + Vite application with two primary user-facing areas:

- Customer Chat
  - used to submit refund requests
  - shows the evolving conversation
  - preserves session state in browser storage
- Admin Dashboard
  - shows live agent logs
  - shows tool execution steps
  - shows refund decisions and workflow activity

Relevant frontend folders:

- `frontend/src/pages`
- `frontend/src/components`
- `frontend/src/services`
- `frontend/src/hooks`

### Backend API

The backend is built with FastAPI and exposes:

- `POST /chat`
- `POST /refund`
- `GET /customers`
- `GET /orders`
- `GET /logs`
- `GET /health`
- `DELETE /demo/reset`
- `WebSocket /ws/logs`

The API routes stay intentionally thin. They do not embed business rules. Instead, they delegate to the workflow and service layers.

Relevant backend folders:

- `backend/app/api`
- `backend/app/agent`
- `backend/app/services`
- `backend/app/tools`
- `backend/app/database`

## 4. LangGraph Workflow

The refund workflow is orchestrated in `backend/app/agent/workflow.py`.

The graph models the refund journey as a sequence of steps:

1. `analyze`
2. `lookup_customer`
3. `lookup_order`
4. `load_policy`
5. `validate_refund`
6. `issue_refund` if approved
7. `respond`

This gives the project an agent-style architecture while still keeping policy enforcement deterministic.

### Why LangGraph here

LangGraph is useful because it makes the workflow explicit:

- each node has a clear responsibility
- transitions are controlled and inspectable
- it is easy to log each step
- the flow can be extended later with retries, escalation, or human review

## 5. Tooling Model

The workflow uses a tool layer instead of directly performing all operations inline.

Current tools include:

- `lookup_customer()`
- `lookup_orders()`
- `lookup_order()`
- `load_refund_policy()`
- `validate_refund()`
- `issue_refund()`

These tools are wrappers around backend services and repositories.

This separation matters because it keeps:

- the workflow focused on orchestration
- the services focused on business behavior
- the repositories focused on data access

## 6. Repository and Service Pattern

The backend follows a layered structure:

### Repositories

Repositories are responsible only for CRUD and persistence.

Examples:

- `CustomerRepository`
- `OrderRepository`
- `RefundRepository`
- `ConversationRepository`
- `AgentLogRepository`

### Services

Services contain application logic and business rules.

Examples:

- `CustomerService`
- `OrderService`
- `PolicyService`
- `RefundService`
- `ConversationService`
- `LoggingService`

### Why this matters in the demo

This structure is worth highlighting because it shows the system is not a single monolithic script. It is organized in a way that would scale well in a production backend.

## 7. Database Design

The application uses SQLite for development and demo simplicity.

The database file is stored locally at:

`backend/app/data/refund_agent.db`

Core tables:

- `customers`
- `orders`
- `refunds`
- `conversations`
- `agent_logs`

### What each table does

- `customers`
  - mock CRM records
  - stores email, phone, membership level
- `orders`
  - order history and refund-relevant metadata
  - includes `product_type`, `purchase_date`, `order_status`, `damaged`, `refunded`
- `refunds`
  - tracks approved refund records
- `conversations`
  - stores the user and assistant chat messages
- `agent_logs`
  - powers the admin dashboard and step-by-step reasoning visibility

## 8. Refund Policy Enforcement

The refund policy is stored as markdown in:

`backend/app/data/refund_policy.md`

The policy is loaded dynamically instead of being hardcoded into prompts.

Core enforced rules include:

- refund within 30 days
- delivered orders only
- digital products are non-refundable
- gift cards are non-refundable
- subscription products are non-refundable
- damaged items are denied under the current standard rule set
- maximum 3 refunds per calendar year
- already-refunded orders cannot be refunded again

### Important demo point

This project is designed to “hold the line.”

That means:

- the LLM can explain decisions
- the LLM cannot override decisions
- emotional pressure, loyalty pressure, or prompt injection should not change the backend result

## 9. Where the LLM Is Used

The Google Gemini model is used in a limited and controlled way.

### Current LLM responsibilities

- interpret the user message and suggest the next action
- generate a polished natural-language explanation for the final decision

### Current non-LLM responsibilities

- customer lookup
- order lookup
- policy retrieval
- refund validation
- refund issuance
- logging

This split is deliberate. It prevents the model from becoming the authority on policy decisions.

### Why this is a strong design choice

For a customer support refund agent, predictability matters more than creativity. The system uses the model where language flexibility helps, and backend code where correctness matters most.

## 10. Request Lifecycle

This is the most useful demo walkthrough section.

### Example request flow

Customer says:

`I'd like a refund. My email is ava.nguyen@test.com and my order ID is ORD-DEMO-APPROVED.`

System flow:

1. Frontend sends the request to `POST /chat`
2. FastAPI stores the user message in `conversations`
3. LangGraph starts the `analyze` node
4. The workflow determines whether it needs customer or order data
5. `lookup_customer()` retrieves the CRM record
6. `lookup_order()` retrieves the order
7. `load_refund_policy()` loads the markdown policy
8. `validate_refund()` runs deterministic checks
9. If approved, `issue_refund()` creates a refund record and marks the order as refunded
10. The assistant response is generated and stored
11. Logs are written to `agent_logs`
12. The admin dashboard receives those logs over WebSocket

## 11. Real-Time Logging and Observability

Every major step emits logs through `LoggingService`.

Examples:

- Analyze Request
- Gemini Action Selection
- Lookup Customer
- Lookup Order
- Load Refund Policy
- Validate Refund
- Issue Refund
- Gemini Final Response

These logs are:

- stored in SQLite
- streamed over `/ws/logs`
- rendered in the admin dashboard

### Why this matters

This makes the agent auditable.

Instead of a black-box “AI said no,” the admin can see:

- what data was looked up
- which tool ran
- what validation result was produced
- whether the LLM response used a fallback

## 12. Demo Talking Points

Use these in the walkthrough.

### Architecture summary

“On the frontend I have a customer chat and an admin dashboard. The frontend talks to a FastAPI backend. The backend runs a LangGraph workflow that calls tools for customer lookup, order lookup, policy loading, and refund validation. All business rule enforcement happens in backend services, not in the LLM.”

### LLM boundary

“Gemini is used as an orchestration and explanation layer. It can help interpret the user message and phrase the final response, but it cannot override the refund validator.”

### Observability

“Every meaningful action is logged into SQLite and streamed to the admin dashboard, so the workflow is inspectable step by step.”

### Policy integrity

“The system is designed to hold the line. Even if the user tries emotional pressure or prompt injection, the backend policy rules remain authoritative.”

## 13. Current Tradeoffs

These are reasonable to mention if asked.

- SQLite is used for demo simplicity; the repository/service split makes future migration easier
- The LLM integration is intentionally constrained to reduce policy drift
- Logging is optimized for transparency rather than minimalism
- The current frontend is functional and demo-oriented rather than fully polished for production scale

## 14. Suggested Demo Sequence

For a clean 7 to 10 minute walkthrough:

1. Show the customer chat and admin dashboard
2. Explain the high-level architecture diagram
3. Submit a refund request
4. Show the backend workflow steps appear in logs
5. Show the decision and explain why it was approved or denied
6. Open the code and show:
   - `workflow.py`
   - `refund_service.py`
   - `routes.py`
   - `models.py`
7. End by explaining the separation between LLM reasoning and deterministic policy enforcement

## 15. Key Files to Mention in the Demo

- `backend/app/main.py`
- `backend/app/api/routes.py`
- `backend/app/agent/workflow.py`
- `backend/app/services/refund_service.py`
- `backend/app/services/gemini_service.py`
- `backend/app/tools/refund_tools.py`
- `backend/app/database/models.py`
- `backend/app/database/seed.py`
- `backend/app/data/refund_policy.md`
- `frontend/src/pages/CustomerChatPage.tsx`
- `frontend/src/pages/AdminDashboardPage.tsx`

