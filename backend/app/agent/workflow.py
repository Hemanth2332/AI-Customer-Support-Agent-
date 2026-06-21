from __future__ import annotations

import json
import re

from langgraph.graph import END, StateGraph
from sqlalchemy.orm import Session

from app.agent.prompts import ANALYZE_PROMPT, EXPLAIN_PROMPT
from app.agent.state import AgentState
from app.services.gemini_service import GeminiService
from app.tools.refund_tools import RefundTools


class RefundAgentWorkflow:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.tools = RefundTools(session)
        self.llm = GeminiService()
        self.graph = self._build_graph().compile()

    def _state_summary(self, state: AgentState) -> str:
        summary = {
            "email": state.get("email"),
            "order_id": state.get("order_id"),
            "has_customer": bool(state.get("customer")),
            "has_order": bool(state.get("order")),
            "has_policy": bool(state.get("policy")),
            "has_validation": bool(state.get("validation")),
        }
        return json.dumps(summary)

    def _build_graph(self):
        graph = StateGraph(AgentState)
        graph.add_node("analyze", self.analyze_request)
        graph.add_node("lookup_customer", self.lookup_customer)
        graph.add_node("lookup_order", self.lookup_order)
        graph.add_node("load_policy", self.load_policy)
        graph.add_node("validate_refund", self.validate_refund)
        graph.add_node("issue_refund", self.issue_refund)
        graph.add_node("respond", self.respond)

        graph.set_entry_point("analyze")
        graph.add_conditional_edges(
            "analyze",
            self.route_from_action,
            {
                "lookup_customer": "lookup_customer",
                "lookup_order": "lookup_order",
                "load_policy": "load_policy",
                "validate_refund": "validate_refund",
                "respond": "respond",
            },
        )
        graph.add_edge("lookup_customer", "analyze")
        graph.add_edge("lookup_order", "analyze")
        graph.add_edge("load_policy", "analyze")
        graph.add_conditional_edges(
            "validate_refund",
            lambda state: "issue_refund" if state["decision"]["status"] == "APPROVED" else "respond",
            {"issue_refund": "issue_refund", "respond": "respond"},
        )
        graph.add_edge("issue_refund", "respond")
        graph.add_edge("respond", END)
        return graph

    async def analyze_request(self, state: AgentState) -> AgentState:
        log_record = await self.tools.logging_service.log(
            session_id=state["session_id"],
            step="Analyze Request",
            status="IN_PROGRESS",
            details={"message": state["user_message"]},
        )
        previous_email = state.get("email")
        previous_order_id = state.get("order_id")
        email_match = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", state["user_message"])
        order_match = re.search(r"\bORD-[A-Z0-9-]+\b", state["user_message"], re.IGNORECASE)
        fallback = {
            "intent": (
                "refund_request"
                if "refund" in state["user_message"].lower() or state.get("email")
                else "general_support"
            ),
            "pending_action": "ask_email",
            "email": email_match.group(0).lower() if email_match else state.get("email"),
            "order_id": order_match.group(0).upper() if order_match else state.get("order_id"),
        }
        if fallback["email"] and not state.get("customer"):
            fallback["pending_action"] = "lookup_customer"
        elif state.get("customer") and fallback["order_id"] and not state.get("order"):
            fallback["pending_action"] = "lookup_order"
        elif state.get("customer") and state.get("order") and not state.get("policy"):
            fallback["pending_action"] = "load_policy"
        elif state.get("customer") and state.get("order") and state.get("policy") and not state.get("validation"):
            fallback["pending_action"] = "validate_refund"
        elif state.get("customer") and not fallback["order_id"]:
            fallback["pending_action"] = "respond"
        elif fallback["intent"] != "refund_request":
            fallback["pending_action"] = "respond"

        prompt = ANALYZE_PROMPT.format(
            state_summary=self._state_summary(state),
            user_message=state["user_message"],
        )
        llm_log = await self.tools.logging_service.log(
            session_id=state["session_id"],
            step="Gemini Action Selection",
            status="IN_PROGRESS",
            tool_name="gemini.choose_action",
            details={
                "model_name": self.llm.settings.model_name,
                "gemini_enabled": self.llm.enabled,
                "fallback_preview": fallback,
            },
        )
        result, llm_meta = self.llm.choose_action(prompt, fallback)
        await self.tools.logging_service.update_log(
            llm_log,
            status="FALLBACK" if llm_meta.get("used_fallback") else "SUCCESS",
            details=llm_meta,
            tool_name="gemini.choose_action",
        )
        state["intent"] = result.get("intent", fallback["intent"])
        state["email"] = result.get("email") or fallback["email"]
        state["order_id"] = result.get("order_id") or fallback["order_id"]

        email_changed = bool(previous_email and state.get("email") and previous_email != state["email"])
        order_changed = bool(previous_order_id and state.get("order_id") and previous_order_id != state["order_id"])

        if email_changed:
            state["customer"] = None
            state["orders"] = []
            state["order"] = None
            state["policy"] = None
            state["validation"] = None
            state["decision"] = None
            state["response_text"] = None

        if order_changed:
            state["order"] = None
            state["policy"] = None
            state["validation"] = None
            state["decision"] = None
            state["response_text"] = None

        if state.get("customer") and state.get("order") and state["order"].get("order_id") != state.get("order_id"):
            state["order"] = None
            state["policy"] = None
            state["validation"] = None
            state["decision"] = None

        if state.get("decision") and state["decision"].get("order_id") != state.get("order_id"):
            state["validation"] = None
            state["decision"] = None

        if state.get("customer") and state["customer"].get("email") != state.get("email"):
            state["customer"] = None
            state["orders"] = []
            state["order"] = None
            state["policy"] = None
            state["validation"] = None
            state["decision"] = None

        if state.get("email") and not state.get("customer"):
            fallback["pending_action"] = "lookup_customer"
        elif state.get("customer") and state.get("order_id") and not state.get("order"):
            fallback["pending_action"] = "lookup_order"
        elif state.get("customer") and state.get("order") and not state.get("policy"):
            fallback["pending_action"] = "load_policy"
        elif state.get("customer") and state.get("order") and state.get("policy") and not state.get("validation"):
            fallback["pending_action"] = "validate_refund"

        state["pending_action"] = result.get("pending_action", fallback["pending_action"])
        state["current_step"] = f"Pending: {state['pending_action']}"

        if state["pending_action"] == "ask_email":
            state["response_text"] = (
                "I can help with that refund request. Could you share the email address used for the order?"
            )
            state["pending_action"] = "respond"
        elif state.get("customer") and not state.get("order_id") and state["intent"] == "refund_request":
            state["response_text"] = (
                "I found your customer profile. Which order would you like refunded? Please share the order ID."
            )
            state["pending_action"] = "respond"
        await self.tools.logging_service.update_log(
            log_record,
            status="SUCCESS",
            details={
                "message": state["user_message"],
                "intent": state["intent"],
                "next_action": state["pending_action"],
                "email": state.get("email"),
                "order_id": state.get("order_id"),
            },
        )
        return state

    def route_from_action(self, state: AgentState) -> str:
        action = state["pending_action"]
        if action in {"lookup_customer", "lookup_order", "load_policy", "validate_refund", "respond"}:
            return action
        return "respond"

    async def lookup_customer(self, state: AgentState) -> AgentState:
        customer = self.tools.lookup_customer(state["email"])
        await self.tools.logging_service.log(
            session_id=state["session_id"],
            step="Lookup Customer",
            status="SUCCESS" if customer else "NOT_FOUND",
            tool_name="lookup_customer",
            details={"email": state["email"], "found": bool(customer)},
        )
        if customer:
            state["customer"] = {
                "id": customer.id,
                "customer_id": customer.customer_id,
                "full_name": customer.full_name,
                "email": customer.email,
                "membership_level": customer.membership_level,
            }
            orders = self.tools.lookup_orders(customer.id)
            state["orders"] = [
                {
                    "order_id": order.order_id,
                    "product_name": order.product_name,
                    "purchase_date": order.purchase_date.isoformat(),
                    "status": order.order_status,
                    "refunded": order.refunded,
                }
                for order in orders
            ]
        else:
            state["response_text"] = (
                "I couldn't find a customer profile for that email address. Please double-check it and try again."
            )
            state["pending_action"] = "respond"
        return state

    async def lookup_order(self, state: AgentState) -> AgentState:
        order = self.tools.lookup_order(state["order_id"])
        order_allowed = bool(order and state.get("customer") and order.customer_id == state["customer"]["id"])
        await self.tools.logging_service.log(
            session_id=state["session_id"],
            step="Lookup Order",
            status="SUCCESS" if order_allowed else "NOT_FOUND",
            tool_name="lookup_order",
            details={"order_id": state["order_id"], "found": order_allowed},
        )
        if order_allowed and order:
            state["order"] = {
                "id": order.id,
                "order_id": order.order_id,
                "product_name": order.product_name,
                "product_type": order.product_type,
                "purchase_date": order.purchase_date.isoformat(),
                "delivery_date": order.delivery_date.isoformat() if order.delivery_date else None,
                "order_status": order.order_status,
                "damaged": order.damaged,
                "refunded": order.refunded,
                "price": order.price,
                "quantity": order.quantity,
            }
        else:
            state["response_text"] = (
                "I couldn't match that order to your account. Please check the order ID and try again."
            )
            state["pending_action"] = "respond"
        return state

    async def load_policy(self, state: AgentState) -> AgentState:
        state["policy"] = self.tools.load_refund_policy()
        await self.tools.logging_service.log(
            session_id=state["session_id"],
            step="Load Refund Policy",
            status="SUCCESS",
            tool_name="load_refund_policy",
            details={"policy_loaded": True},
        )
        return state

    async def validate_refund(self, state: AgentState) -> AgentState:
        customer_model = self.tools.customer_service.lookup_customer(email=state["customer"]["email"])
        order_model = self.tools.order_service.lookup_order(state["order"]["order_id"])
        assert customer_model is not None
        assert order_model is not None
        validation, context = self.tools.validate_refund(
            customer=customer_model,
            order=order_model,
            request_reason=state["user_message"],
        )
        state["validation"] = validation.model_dump()
        state["decision"] = {
            "status": validation.status,
            "reason": validation.reason,
            "policy_rules": validation.satisfied_rules if validation.approved else validation.violated_rules,
            "order_id": order_model.order_id,
            "customer_email": customer_model.email,
        }
        await self.tools.logging_service.log(
            session_id=state["session_id"],
            step="Validate Refund",
            status=validation.status,
            tool_name="validate_refund",
            details={
                "approved": validation.approved,
                "reason": validation.reason,
                "satisfied_rules": validation.satisfied_rules,
                "violated_rules": validation.violated_rules,
                "policy_rules": context.policy_rules,
            },
        )
        return state

    async def issue_refund(self, state: AgentState) -> AgentState:
        customer_model = self.tools.customer_service.lookup_customer(email=state["customer"]["email"])
        order_model = self.tools.order_service.lookup_order(state["order"]["order_id"])
        assert customer_model is not None
        assert order_model is not None
        refund = self.tools.issue_refund(
            customer=customer_model,
            order=order_model,
            reason=state["decision"]["reason"],
        )
        state["decision"]["refund_id"] = refund.refund_id
        await self.tools.logging_service.log(
            session_id=state["session_id"],
            step="Issue Refund",
            status="SUCCESS",
            tool_name="issue_refund",
            details={"refund_id": refund.refund_id, "order_id": order_model.order_id},
        )
        return state

    async def respond(self, state: AgentState) -> AgentState:
        if state.get("response_text"):
            return state

        if state.get("decision"):
            fallback = (
                f"Your refund request has been {state['decision']['status'].lower()} because "
                f"{state['decision']['reason'].rstrip('.')}."
            )
            prompt = EXPLAIN_PROMPT.format(
                decision_payload=json.dumps(state["decision"]),
                policy_rules="\n".join(state["decision"]["policy_rules"]),
                user_message=state["user_message"],
            )
            llm_log = await self.tools.logging_service.log(
                session_id=state["session_id"],
                step="Gemini Final Response",
                status="IN_PROGRESS",
                tool_name="gemini.explain_decision",
                details={
                    "model_name": self.llm.settings.model_name,
                    "gemini_enabled": self.llm.enabled,
                    "decision_status": state["decision"]["status"],
                },
            )
            response_text, llm_meta = self.llm.explain_decision(prompt, fallback)
            state["response_text"] = response_text
            await self.tools.logging_service.update_log(
                llm_log,
                status="FALLBACK" if llm_meta.get("used_fallback") else "SUCCESS",
                details=llm_meta,
                tool_name="gemini.explain_decision",
            )
        elif state.get("intent") == "refund_request" and state.get("orders"):
            order_summaries = ", ".join(order["order_id"] for order in state["orders"][:5])
            state["response_text"] = (
                "I found your account. Please tell me which order you'd like refunded. "
                f"Recent orders: {order_summaries}."
            )
        else:
            state["response_text"] = (
                "I can help with refund requests. Share the email address used for the order, and I'll look up your account."
            )
        return state

    async def run(self, session_id: str, message: str, prior_state: dict | None = None) -> AgentState:
        preserved_orders = (prior_state or {}).get("orders", [])
        state: AgentState = {
            **(prior_state or {}),
            "session_id": session_id,
            "user_message": message,
            "current_step": "Starting",
            "orders": preserved_orders,
        }
        return await self.graph.ainvoke(state)
