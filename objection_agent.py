from typing import Tuple, Dict, Any
from agents.base_agent import BaseAgent
from utils.models import AgentRole, CallContext
from utils.config import OBJECTION_KNOWLEDGE_BASE

class ObjectionAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            role=AgentRole.OBJECTION,
            name="Objection Handling Agent",
            description="Addresses customer concerns regarding pricing, competitors, security, and integration capabilities."
        )

    def process_turn(
        self, 
        user_message: str, 
        context: CallContext, 
        llm_service: Any = None
    ) -> Tuple[str, Dict[str, Any]]:
        msg_lower = user_message.lower()
        matched_category = "general"
        matched_kb_answer = None

        for category, info in OBJECTION_KNOWLEDGE_BASE.items():
            if any(kw in msg_lower for kw in info["keywords"]):
                matched_category = category
                matched_kb_answer = info["answer"]
                break

        prompt = (
            f"You are CallIQ's Objection Handling Specialist. "
            f"User raised concern: '{user_message}'. "
            f"Approved Knowledge Base reference: '{matched_kb_answer or 'CallIQ is designed for seamless, high-ROI sales automation.'}'. "
            "Acknowledge the user's concern empathically, provide the accurate fact, and transition back to scheduling a brief demo."
        )

        if llm_service and hasattr(llm_service, "generate"):
            response_text = llm_service.generate(prompt, context=context)
        else:
            if matched_kb_answer:
                response_text = f"I completely understand that concern. {matched_kb_answer} Does that align with what {context.lead.company} is looking for?"
            else:
                response_text = f"That's a great question. CallIQ is engineered specifically to eliminate that pain point for sales leaders like yourself at {context.lead.company}. I'd love to show you a live preview on a brief 10-minute call. How does tomorrow sound?"

        metadata = {
            "agent_role": self.role.value,
            "objection_category": matched_category,
            "resolved": True
        }
        return response_text, metadata
