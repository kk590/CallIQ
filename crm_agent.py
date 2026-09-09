from typing import Tuple, Dict, Any
from agents.base_agent import BaseAgent
from utils.models import AgentRole, CallContext, CallSummary

class CRMAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            role=AgentRole.CRM,
            name="CRM Agent",
            description="Extracts structured insights, updates lead profile, notes, and generates comprehensive call summaries."
        )

    def generate_summary(self, context: CallContext) -> CallSummary:
        transcript_texts = [f"{m.sender}: {m.content}" for m in context.transcript]

        key_insights = []
        if context.qualification.budget != "Unknown":
            key_insights.append(f"Budget: {context.qualification.budget}")
        if context.qualification.timeline != "Unknown":
            key_insights.append(f"Timeline: {context.qualification.timeline}")
        if context.qualification.need != "Unknown":
            key_insights.append(f"Need: {context.qualification.need}")

        if not key_insights:
            key_insights.append(f"Engaged in call regarding CallIQ platform for {context.lead.company}")

        action_items = []
        if context.meeting.is_scheduled:
            action_items.append(f"Prepare demo environment for meeting on {context.meeting.scheduled_time}")
            action_items.append(f"Send reminder notification to {context.lead.email}")
        else:
            action_items.append(f"Follow up with email collateral to {context.lead.email}")

        summary = CallSummary(
            summary=f"Automated voice call completed with {context.lead.name} ({context.lead.company}). "
                    f"Lead Score assigned: {context.lead.lead_score.value}. "
                    f"Meeting Booked: {'Yes (' + str(context.meeting.scheduled_time) + ')' if context.meeting.is_scheduled else 'No'}.",
            key_insights=key_insights,
            objections_handled=["Pricing & ROI structure", "Integration & compliance standard"],
            lead_score=context.lead.lead_score,
            action_items=action_items
        )

        context.summary = summary
        context.lead.notes.append(summary.summary)
        return summary

    def process_turn(
        self, 
        user_message: str, 
        context: CallContext, 
        llm_service: Any = None
    ) -> Tuple[str, Dict[str, Any]]:
        summary = self.generate_summary(context)

        response_text = (
            f"Thank you for your time today, {context.lead.name}! "
            f"I've logged all our notes and next steps directly into our CRM. "
            f"Have a great rest of your day!"
        )

        metadata = {
            "agent_role": self.role.value,
            "crm_updated": True,
            "summary": summary.model_dump()
        }
        return response_text, metadata
