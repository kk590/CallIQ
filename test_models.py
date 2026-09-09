from utils.models import Lead, Campaign, CallContext, LeadScore, BANTQualification, MeetingDetails

def test_lead_model_defaults():
    lead = Lead(
        id="lead_test_1",
        name="John Doe",
        company="Acme Corp",
        position="CTO",
        email="john@acme.com",
        phone="+1 555-0100"
    )
    assert lead.id == "lead_test_1"
    assert lead.lead_score == LeadScore.COLD
    assert lead.meeting.is_scheduled is False
    assert lead.status == "New"

def test_campaign_model():
    campaign = Campaign(
        id="camp_test_1",
        name="Test Outbound",
        target_audience="CTOs"
    )
    assert campaign.id == "camp_test_1"
    assert campaign.total_calls == 0
    assert campaign.meetings_booked == 0
