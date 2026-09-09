from enum import Enum
from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field

class AgentRole(str, Enum):
    ORCHESTRATOR = "Conversation Orchestrator"
    SALES = "Sales Agent"
    QUALIFICATION = "Lead Qualification Agent"
    OBJECTION = "Objection Handling Agent"
    MEETING = "Meeting Agent"
    CRM = "CRM Agent"

class LeadScore(str, Enum):
    UNQUALIFIED = "Unqualified"
    COLD = "Cold"
    WARM = "Warm"
    HOT = "Hot"

class BANTQualification(BaseModel):
    budget: Optional[str] = "Unknown"
    authority: Optional[str] = "Unknown"
    need: Optional[str] = "Unknown"
    timeline: Optional[str] = "Unknown"
    score: LeadScore = LeadScore.COLD
    confidence: float = 0.5
    notes: Optional[str] = ""

class MeetingDetails(BaseModel):
    is_scheduled: bool = False
    scheduled_time: Optional[str] = None
    attendee_name: Optional[str] = None
    attendee_email: Optional[str] = None
    meeting_topic: Optional[str] = "CallIQ Demo & Solution Deep Dive"
    notes: Optional[str] = None

class Message(BaseModel):
    sender: str  # "User" or AgentRole.value
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)
    agent_role: Optional[AgentRole] = None
    intent: Optional[str] = None
    audio_mock_url: Optional[str] = None

class Lead(BaseModel):
    id: str
    name: str
    company: str
    position: str
    email: str
    phone: str
    status: str = "New"
    lead_score: LeadScore = LeadScore.COLD
    bant: BANTQualification = Field(default_factory=BANTQualification)
    meeting: MeetingDetails = Field(default_factory=MeetingDetails)
    notes: List[str] = Field(default_factory=list)
    call_count: int = 0
    last_contact: Optional[datetime] = None

class Campaign(BaseModel):
    id: str
    name: str
    product_name: str = "CallIQ Voice AI Platform"
    target_audience: str = "B2B Sales & Marketing Leaders"
    value_proposition: str = "Automates outbound sales calls with multi-agent voice AI, increasing meeting booking rates by 3x."
    status: str = "Active"
    leads: List[Lead] = Field(default_factory=list)
    total_calls: int = 0
    meetings_booked: int = 0
    created_at: datetime = Field(default_factory=datetime.now)

class CallSummary(BaseModel):
    summary: str = ""
    key_insights: List[str] = Field(default_factory=list)
    objections_handled: List[str] = Field(default_factory=list)
    lead_score: LeadScore = LeadScore.COLD
    action_items: List[str] = Field(default_factory=list)

class CallContext(BaseModel):
    call_id: str
    lead: Lead
    campaign: Campaign
    transcript: List[Message] = Field(default_factory=list)
    active_agent: AgentRole = AgentRole.SALES
    previous_agent: Optional[AgentRole] = None
    detected_intent: Optional[str] = "Greeting"
    qualification: BANTQualification = Field(default_factory=BANTQualification)
    meeting: MeetingDetails = Field(default_factory=MeetingDetails)
    summary: Optional[CallSummary] = None
    is_active: bool = True
    start_time: datetime = Field(default_factory=datetime.now)
    end_time: Optional[datetime] = None
