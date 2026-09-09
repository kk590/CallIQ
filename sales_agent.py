from typing import Tuple, Dict, Any
from agents.base_agent import BaseAgent
from utils.models import AgentRole, CallContext

class SalesAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            role=AgentRole.SALES,
            name="Sales Agent",
            description="Leads discovery conversations, articulates product value proposition, and drives sales engagement."
        )

    def process_turn(
        self, 
        user_message: str, 
        context: CallContext, 
        llm_service: Any = None
    ) -> Tuple[str, Dict[str, Any]]:
        prompt = (
            f"You are CallIQ's AI Sales Specialist calling {context.lead.name}, {context.lead.position} at {context.lead.company}. "
            f"Campaign Goal: {context.campaign.value_proposition}. "
            f"User said: '{user_message}'. "
            "Respond in 2-3 concise, engaging sentences. Introduce value, ask a discovery question, or guide towards a demo."
        )

        if llm_service and hasattr(llm_service, "generate"):
            response_text = llm_service.generate(prompt, context=context)
        else:
            if len(context.transcript) <= 1:
                response_text = (
                    f"Hi {context.lead.name}! I'm calling from CallIQ. We help sales teams at companies like {context.lead.company} "
                    "automate outbound calls with voice AI agents to triple booking rates. How are you currently managing lead follow-ups?"
                )
            else:
                response_text = (
                    f"That's very relevant for {context.lead.company}. CallIQ acts as a multi-agent AI sales floor that "
                    "qualifies leads and books meetings automatically 24/7. Would you be open to seeing a quick 10-minute demo this week?"
                )

        metadata = {
            "agent_role": self.role.value,
            "action": "Discovery & Value Pitch"
        }
        return response_text, metadata
