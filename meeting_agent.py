from typing import Tuple, Dict, Any
from agents.base_agent import BaseAgent
from utils.models import AgentRole, CallContext
from utils.config import AVAILABLE_CALENDAR_SLOTS

class MeetingAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            role=AgentRole.MEETING,
            name="Meeting Agent",
            description="Coordinates calendar availability and books sales demonstration appointments."
        )

    def process_turn(
        self, 
        user_message: str, 
        context: CallContext, 
        llm_service: Any = None
    ) -> Tuple[str, Dict[str, Any]]:
        slots_str = ", ".join(AVAILABLE_CALENDAR_SLOTS[:3])
        msg_lower = user_message.lower()

        chosen_slot = None
        for slot in AVAILABLE_CALENDAR_SLOTS:
            day_part = slot.split(" at ")[0].lower()
            if day_part in msg_lower or "yes" in msg_lower or "sure" in msg_lower or "tomorrow" in msg_lower or "sounds good" in msg_lower or "works" in msg_lower:
                chosen_slot = slot
                break

        if not chosen_slot and ("ok" in msg_lower or "fine" in msg_lower or "book" in msg_lower):
            chosen_slot = AVAILABLE_CALENDAR_SLOTS[0]

        if chosen_slot or context.meeting.is_scheduled:
            if not context.meeting.is_scheduled:
                selected_time = chosen_slot if chosen_slot else AVAILABLE_CALENDAR_SLOTS[0]
                context.meeting.is_scheduled = True
                context.meeting.scheduled_time = selected_time
                context.meeting.attendee_name = context.lead.name
                context.meeting.attendee_email = context.lead.email
                context.lead.meeting = context.meeting
                context.campaign.meetings_booked += 1

            response_text = (
                f"Fantastic! I've confirmed your demo session for {context.meeting.scheduled_time}. "
                f"A calendar invite with the video link has been sent to {context.lead.email}. "
                f"Is there any specific topic you'd like our specialist to focus on for {context.lead.company}?"
            )
        else:
            response_text = (
                f"I can get you set up with a tailored demo. Here are a few open times on our team's calendar: "
                f"{slots_str}. Which of those works best for you?"
            )

        metadata = {
            "agent_role": self.role.value,
            "is_scheduled": context.meeting.is_scheduled,
            "scheduled_time": context.meeting.scheduled_time
        }
        return response_text, metadata
