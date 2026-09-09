from typing import Tuple, Dict, Any, Optional
from agents.base_agent import BaseAgent
from utils.models import AgentRole, CallContext
from utils.config import OBJECTION_KNOWLEDGE_BASE

class ConversationOrchestrator(BaseAgent):
    def __init__(self):
        super().__init__(
            role=AgentRole.ORCHESTRATOR,
            name="Conversation Orchestrator",
            description="Analyzes call flow, classifies customer intent, and routes to specialized agents."
        )

    def route_turn(
        self, 
        user_message: str, 
        context: CallContext, 
        llm_service: Any = None
    ) -> AgentRole:
        """
        Determines which specialized agent should handle the user's input.
        """
        msg_lower = user_message.lower().strip()

        # Check for meeting / schedule intent
        meeting_keywords = ["schedule", "demo", "meeting", "book", "calendar", "time", "talk next week", "call me", "available", "slot"]
        if any(kw in msg_lower for kw in meeting_keywords):
            return AgentRole.MEETING

        # Check for qualification details (budget, company size, timeline, authority)
        qualification_keywords = ["budget", "money", "team size", "employees", "timeline", "months", "quarter", "decision maker", "approve", "authority"]
        if any(kw in msg_lower for kw in qualification_keywords):
            return AgentRole.QUALIFICATION

        # Check for objections (pricing, competitors, security, features)
        objection_keywords = []
        for category in OBJECTION_KNOWLEDGE_BASE.values():
            objection_keywords.extend(category["keywords"])

        if any(kw in msg_lower for kw in objection_keywords):
            return AgentRole.OBJECTION

        # Check for wrap-up / CRM summary triggers
        crm_keywords = ["bye", "goodbye", "thank you", "thanks", "send email", "wrap up", "summary"]
        if any(kw in msg_lower for kw in crm_keywords) and len(context.transcript) > 4:
            return AgentRole.CRM

        # Default fallback to Sales Agent for pitch & discovery
        return AgentRole.SALES

    def process_turn(
        self, 
        user_message: str, 
        context: CallContext, 
        llm_service: Any = None
    ) -> Tuple[str, Dict[str, Any]]:
        target_agent_role = self.route_turn(user_message, context, llm_service)
        context.previous_agent = context.active_agent
        context.active_agent = target_agent_role

        metadata = {
            "orchestrator_decision": f"Routed to {target_agent_role.value}",
            "routed_agent": target_agent_role.value
        }
        return f"Orchestrator routed turn to {target_agent_role.value}", metadata
