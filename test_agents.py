from utils.models import CallContext, Lead, Campaign, AgentRole, LeadScore
from agents.orchestrator import ConversationOrchestrator
from agents.sales_agent import SalesAgent
from agents.objection_agent import ObjectionAgent
from agents.qualification_agent import QualificationAgent
from agents.meeting_agent import MeetingAgent
from agents.crm_agent import CRMAgent

def create_mock_context():
    lead = Lead(id="l1", name="Test Lead", company="TestCo", position="VP", email="test@testco.com", phone="123")
    campaign = Campaign(id="c1", name="Test Camp")
    return CallContext(call_id="call_1", lead=lead, campaign=campaign)

def test_orchestrator_routing():
    orch = ConversationOrchestrator()
    ctx = create_mock_context()

    assert orch.route_turn("What is the price of CallIQ?", ctx) == AgentRole.OBJECTION
    assert orch.route_turn("Can we book a demo for Thursday?", ctx) == AgentRole.MEETING
    assert orch.route_turn("Our budget is $50k and we need this ASAP", ctx) == AgentRole.QUALIFICATION
    assert orch.route_turn("Tell me about the value proposition", ctx) == AgentRole.SALES

def test_sales_agent():
    sales = SalesAgent()
    ctx = create_mock_context()
    res, meta = sales.process_turn("Hello", ctx)
    assert len(res) > 0
    assert meta["agent_role"] == AgentRole.SALES.value

def test_objection_agent():
    obj = ObjectionAgent()
    ctx = create_mock_context()
    res, meta = obj.process_turn("Your price seems high", ctx)
    assert "499" in res or "pricing" in res.lower() or "cost" in res.lower() or "CallIQ" in res
    assert meta["objection_category"] == "pricing"

def test_qualification_agent():
    qual = QualificationAgent()
    ctx = create_mock_context()
    res, meta = qual.process_turn("Our budget is $30k and I am the decision maker", ctx)
    assert ctx.lead.lead_score in [LeadScore.WARM, LeadScore.HOT]
    assert meta["assigned_score"] in ["Warm", "Hot"]

def test_meeting_agent():
    mtg = MeetingAgent()
    ctx = create_mock_context()
    res, meta = mtg.process_turn("Tomorrow at 2:00 PM EST works for me", ctx)
    assert ctx.meeting.is_scheduled is True
    assert ctx.meeting.scheduled_time is not None

def test_crm_agent():
    crm = CRMAgent()
    ctx = create_mock_context()
    res, meta = crm.process_turn("Goodbye", ctx)
    assert ctx.summary is not None
    assert meta["crm_updated"] is True
