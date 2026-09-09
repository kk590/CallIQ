import json
import os
from typing import List, Dict, Optional, Any
from datetime import datetime
from utils.models import Lead, Campaign, CallContext, LeadScore
from utils.config import DEFAULT_MOCK_LEADS

class CRMService:
    def __init__(self, data_file: str = "data/crm_store.json"):
        self.data_file = data_file
        self.leads: Dict[str, Lead] = {}
        self.campaigns: Dict[str, Campaign] = {}
        self.call_contexts: Dict[str, CallContext] = {}

        self._initialize_default_data()

    def _initialize_default_data(self):
        """Seed default leads and initial campaign if empty."""
        if not self.leads:
            for lead_dict in DEFAULT_MOCK_LEADS:
                lead = Lead(**lead_dict)
                self.leads[lead.id] = lead

            default_campaign = Campaign(
                id="camp_001",
                name="Q4 Tech Outbound Expansion",
                product_name="CallIQ Multi-Agent Platform",
                target_audience="VP Sales, CTOs, Revenue Ops",
                value_proposition="3x increase in qualified booked meetings via sub-second voice AI agents.",
                leads=list(self.leads.values())
            )
            self.campaigns[default_campaign.id] = default_campaign

    def add_lead(self, lead: Lead) -> Lead:
        self.leads[lead.id] = lead
        return lead

    def get_lead(self, lead_id: str) -> Optional[Lead]:
        return self.leads.get(lead_id)

    def get_all_leads(self) -> List[Lead]:
        return list(self.leads.values())

    def add_campaign(self, campaign: Campaign) -> Campaign:
        self.campaigns[campaign.id] = campaign
        return campaign

    def get_campaign(self, campaign_id: str) -> Optional[Campaign]:
        return self.campaigns.get(campaign_id)

    def get_all_campaigns(self) -> List[Campaign]:
        return list(self.campaigns.values())

    def save_call_context(self, context: CallContext):
        self.call_contexts[context.call_id] = context
        if context.lead.id in self.leads:
            self.leads[context.lead.id] = context.lead

    def get_call_contexts(self) -> List[CallContext]:
        return list(self.call_contexts.values())

    def get_analytics_summary(self) -> Dict[str, Any]:
        all_leads = self.get_all_leads()
        total_leads = len(all_leads)
        total_calls = len(self.call_contexts)
        total_meetings = sum(1 for l in all_leads if l.meeting and l.meeting.is_scheduled)

        score_counts = {
            LeadScore.HOT.value: 0,
            LeadScore.WARM.value: 0,
            LeadScore.COLD.value: 0,
            LeadScore.UNQUALIFIED.value: 0
        }
        for lead in all_leads:
            score_counts[lead.lead_score.value] = score_counts.get(lead.lead_score.value, 0) + 1

        return {
            "total_leads": total_leads,
            "total_calls": total_calls,
            "meetings_booked": total_meetings,
            "conversion_rate": round((total_meetings / total_calls * 100), 1) if total_calls > 0 else 0.0,
            "lead_scores": score_counts
        }
