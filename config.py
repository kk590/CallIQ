"""
Configuration and knowledge base constants for CallIQ platform.
"""

# Approved Knowledge Base for Objection Handling
OBJECTION_KNOWLEDGE_BASE = {
    "pricing": {
        "keywords": ["price", "pricing", "cost", "expensive", "fee", "subscription", "discount", "rates", "how much"],
        "answer": "CallIQ offers tiered usage-based pricing starting at $499/month, which includes 1,000 voice call minutes. Most clients see full ROI within 14 days by converting 3x more cold leads without scaling headcount."
    },
    "competitors": {
        "keywords": ["gong", "outreach", "salesloft", "air.ai", "bland", "retell", "competitor", "alternative"],
        "answer": "Unlike traditional call recording tools (like Gong) or basic single-prompt voice bots, CallIQ uses a modular Multi-Agent architecture. Specialized agents handle sales, objection handling, qualification, and calendar booking dynamically in sub-second response times."
    },
    "security": {
        "keywords": ["security", "soc2", "privacy", "gdpr", "compliance", "hipaa", "data protection"],
        "answer": "CallIQ is SOC-2 Type II compliant, GDPR compliant, and all voice transcripts and customer data are encrypted end-to-end at rest and in transit."
    },
    "features": {
        "keywords": ["crm", "integration", "salesforce", "hubspot", "calendar", "google calendar", "outlook", "latency"],
        "answer": "CallIQ integrates out-of-the-box with HubSpot, Salesforce, Google Calendar, and Outlook, automatically writing back call summaries, transcripts, and scheduled meeting links."
    },
    "human_takeover": {
        "keywords": ["human", "real person", "agent", "transfer", "representative"],
        "answer": "If a prospect requests a human sales rep, CallIQ instantly warm-transfers the call or schedules an urgent callback with a human specialist."
    }
}

# Available Calendar Slots for Meeting Agent
AVAILABLE_CALENDAR_SLOTS = [
    "Tomorrow at 10:00 AM EST",
    "Tomorrow at 2:00 PM EST",
    "Thursday at 11:30 AM EST",
    "Thursday at 3:00 PM EST",
    "Friday at 1:00 PM EST"
]

# Sample Initial Leads
DEFAULT_MOCK_LEADS = [
    {
        "id": "lead_101",
        "name": "Sarah Connor",
        "company": "TechCorp Global",
        "position": "VP of Inside Sales",
        "email": "sarah.connor@techcorp.com",
        "phone": "+1 (555) 019-2831",
        "status": "New",
        "lead_score": "Cold"
    },
    {
        "id": "lead_102",
        "name": "Michael Scott",
        "company": "Dunder Mifflin Paper",
        "position": "Regional Manager",
        "email": "mscott@dundermifflin.com",
        "phone": "+1 (555) 014-9201",
        "status": "New",
        "lead_score": "Cold"
    },
    {
        "id": "lead_103",
        "name": "Elena Rostova",
        "company": "Apex Dynamics",
        "position": "Director of Demand Gen",
        "email": "elena@apexdynamics.io",
        "phone": "+1 (555) 017-4820",
        "status": "New",
        "lead_score": "Cold"
    },
    {
        "id": "lead_104",
        "name": "David Wallace",
        "company": "Suck It Capital",
        "position": "Chief Commercial Officer",
        "email": "dwallace@suckitcap.com",
        "phone": "+1 (555) 012-3390",
        "status": "New",
        "lead_score": "Cold"
    }
]
