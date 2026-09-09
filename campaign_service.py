import uuid
from typing import List, Dict, Any, Callable, Optional
from datetime import datetime
from utils.models import Campaign, Lead, CallContext, Message, AgentRole
from agents.orchestrator import ConversationOrchestrator
from agents.sales_agent import SalesAgent
from agents.objection_agent import ObjectionAgent
from agents.qualification_agent import QualificationAgent
from agents.meeting_agent import MeetingAgent
from agents.crm_agent import CRMAgent
from services.llm_service import LLMService
from services.crm_service import CRMService

class CampaignService:
    def __init__(self, crm_service: CRMService, llm_service: Optional[LLMService] = None):
        self.crm_service = crm_service
        self.llm_service = llm_service or LLMService()

        self.orchestrator = ConversationOrchestrator()
        self.agents = {
            AgentRole.SALES: SalesAgent(),
            AgentRole.OBJECTION: ObjectionAgent(),
            AgentRole.QUALIFICATION: QualificationAgent(),
            AgentRole.MEETING: MeetingAgent(),
            AgentRole.CRM: CRMAgent()
        }

    def simulate_call_for_lead(
        self, 
        campaign: Campaign, 
        lead: Lead, 
        custom_simulated_dialogue: Optional[List[str]] = None,
        progress_callback: Optional[Callable[[str], None]] = None
    ) -> CallContext:
        call_id = f"call_{uuid.uuid4().hex[:8]}"
        context = CallContext(
            call_id=call_id,
            lead=lead,
            campaign=campaign,
            active_agent=AgentRole.SALES
        )

        turns = custom_simulated_dialogue or [
            "Hello, who is calling?",
            "How much does CallIQ cost? Pricing is usually a concern for us.",
            "We have a budget of around $20k and need to implement this within 2 months.",
            "That sounds promising. Can we schedule a quick demo tomorrow at 2:00 PM EST?",
            "Great, thank you! Send over the details."
        ]

        greeting_text = (
            f"Hi {lead.name}! I'm calling from CallIQ regarding how we help {lead.company} "
            "automate outbound voice calls and boost meeting bookings. Do you have two minutes?"
        )
        context.transcript.append(Message(sender=AgentRole.SALES.value, content=greeting_text, agent_role=AgentRole.SALES))

        for user_utterance in turns:
            if progress_callback:
                progress_callback(f"Calling {lead.name}... User: '{user_utterance[:30]}...'")

            context.transcript.append(Message(sender="User", content=user_utterance))

            routed_role = self.orchestrator.route_turn(user_utterance, context, self.llm_service)
            context.previous_agent = context.active_agent
            context.active_agent = routed_role

            active_agent_obj = self.agents.get(routed_role, self.agents[AgentRole.SALES])
            agent_response, metadata = active_agent_obj.process_turn(user_utterance, context, self.llm_service)

            context.transcript.append(
                Message(
                    sender=routed_role.value, 
                    content=agent_response, 
                    agent_role=routed_role,
                    intent=metadata.get("action") or metadata.get("objection_category")
                )
            )

        crm_agent = self.agents[AgentRole.CRM]
        summary_text, summary_meta = crm_agent.process_turn("Wrap up call", context, self.llm_service)
        context.transcript.append(
            Message(sender=AgentRole.CRM.value, content=summary_text, agent_role=AgentRole.CRM)
        )

        lead.status = "Completed"
        lead.last_contact = datetime.now()
        lead.call_count += 1
        campaign.total_calls += 1

        self.crm_service.save_call_context(context)
        return context

    def run_batch_campaign(
        self, 
        campaign_id: str, 
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> List[CallContext]:
        campaign = self.crm_service.get_campaign(campaign_id)
        if not campaign:
            raise ValueError(f"Campaign {campaign_id} not found.")

        completed_contexts = []
        total_leads = len(campaign.leads)

        for idx, lead in enumerate(campaign.leads):
            if progress_callback:
                pct = (idx + 1) / total_leads
                progress_callback(pct, f"Simulating voice call {idx + 1}/{total_leads} for {lead.name} ({lead.company})")

            ctx = self.simulate_call_for_lead(campaign, lead)
            completed_contexts.append(ctx)

        campaign.status = "Completed"
        return completed_contexts
