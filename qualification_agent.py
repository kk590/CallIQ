from typing import Tuple, Dict, Any
from agents.base_agent import BaseAgent
from utils.models import AgentRole, CallContext, LeadScore

class QualificationAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            role=AgentRole.QUALIFICATION,
            name="Lead Qualification Agent",
            description="Evaluates lead fit, BANT parameters (Budget, Authority, Need, Timeline), and calculates Lead Score."
        )

    def process_turn(
        self, 
        user_message: str, 
        context: CallContext, 
        llm_service: Any = None
    ) -> Tuple[str, Dict[str, Any]]:
        msg_lower = user_message.lower()

        if "budget" in msg_lower or "$" in msg_lower or "k" in msg_lower:
            context.qualification.budget = user_message
        if any(term in msg_lower for term in ["ceo", "vp", "director", "manager", "approve", "decide", "i decide", "my team"]):
            context.qualification.authority = "Decision Maker / Key Stakeholder"
        if any(term in msg_lower for term in ["need", "problem", "looking", "automate", "scale", "struggling"]):
            context.qualification.need = user_message
        if any(term in msg_lower for term in ["month", "quarter", "asap", "immediately", "weeks", "year"]):
            context.qualification.timeline = user_message

        score = LeadScore.COLD
        score_points = 0
        if context.qualification.budget != "Unknown":
            score_points += 1
        if context.qualification.authority != "Unknown":
            score_points += 1
        if context.qualification.need != "Unknown":
            score_points += 1
        if context.qualification.timeline != "Unknown":
            score_points += 1

        if score_points >= 3:
            score = LeadScore.HOT
        elif score_points >= 1:
            score = LeadScore.WARM
        else:
            score = LeadScore.COLD

        context.qualification.score = score
        context.lead.lead_score = score

        prompt = (
            f"You are CallIQ's Qualification Agent talking to {context.lead.name}. "
            f"Current Qualification status: Score={score.value}, Budget={context.qualification.budget}, Timeline={context.qualification.timeline}. "
            f"User input: '{user_message}'. "
            "Acknowledge their info, confirm the fit, and propose locking in a time with our product team."
        )

        if llm_service and hasattr(llm_service, "generate"):
            response_text = llm_service.generate(prompt, context=context)
        else:
            response_text = (
                f"Thanks for sharing that detail, {context.lead.name}. Based on {context.lead.company}'s objectives, "
                f"it sounds like a great fit for CallIQ. Since you're targeting {context.qualification.timeline or 'this quarter'}, "
                "I'd suggest setting up a 15-minute intro with our solutions specialist. Shall we reserve a slot?"
            )

        metadata = {
            "agent_role": self.role.value,
            "assigned_score": score.value,
            "bant_status": context.qualification.model_dump()
        }
        return response_text, metadata
