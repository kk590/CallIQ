# CallIQ • Multi-Agent AI Voice Sales & Marketing Platform

CallIQ is an AI-powered multi-agent voice sales platform designed to automate cold outbound calling, lead discovery, objection handling, lead qualification (BANT), meeting booking, and CRM sync.

This repository provides a modular, lightweight Python implementation with a Streamlit interactive dashboard that runs out-of-the-box using either OpenAI models or an offline fallback agent engine.

---

## 🏗 Architecture & Multi-Agent Flow

CallIQ replaces monolithic bot scripts with a **modular Multi-Agent System** that shares a unified conversation context (`CallContext`):

```
                       ┌─────────────────────────────────┐
                       │   Conversation Orchestrator     │
                       └────────────────┬────────────────┘
                                        │
           ┌────────────────────────────┼────────────────────────────┐
           ▼                            ▼                            ▼
┌────────────────────┐       ┌────────────────────┐       ┌────────────────────┐
│   Sales Agent      │       │ Objection Handling │       │ Lead Qualification │
│ (Discovery Pitch)  │       │ (Approved KB Match)│       │  (BANT Scoring)    │
└────────────────────┘       └────────────────────┘       └────────────────────┘
           │                            │                            │
           └────────────────────────────┼────────────────────────────┘
                                        │
                                        ▼
                       ┌─────────────────────────────────┐
                       │   Meeting Booking Agent         │
                       └────────────────┬────────────────┘
                                        │
                                        ▼
                       ┌─────────────────────────────────┐
                       │       CRM Agent                 │
                       │ (Structured Notes & Summaries)  │
                       └─────────────────────────────────┘
```

### Specialized Agents Overview:
1. **Conversation Orchestrator**: Evaluates utterance intent and dynamically routes turns to specialized agents.
2. **Sales Agent**: Delivers product value propositions, conducts discovery, and guides prospects.
3. **Objection Handling Agent**: Resolves pricing, feature, security, and competitor concerns using approved knowledge base tokens.
4. **Lead Qualification Agent**: Evaluates Budget, Authority, Need, and Timeline (BANT) to dynamically assign lead scores (**Cold**, **Warm**, **Hot**).
5. **Meeting Agent**: Checks calendar availability and books demo appointments directly into prospect context.
6. **CRM Agent**: Extracts key insights, formats structured notes, and writes back call transcripts & summaries.

---

## 📁 Repository Structure

```
.
├── app.py                   # Streamlit multi-tab dashboard interface
├── agents/                  # Multi-Agent logic
│   ├── base_agent.py        # Base agent interface
│   ├── orchestrator.py      # Conversation orchestrator agent
│   ├── sales_agent.py       # Discovery & sales pitch agent
│   ├── objection_agent.py   # Knowledge-based objection handler
│   ├── qualification_agent.py # BANT qualification & lead scoring agent
│   ├── meeting_agent.py     # Calendar slot booking agent
│   └── crm_agent.py         # Summary & CRM log agent
├── services/                # Core business logic services
│   ├── llm_service.py       # OpenAI LLM integration with smart offline fallback
│   ├── voice_service.py     # Simulated STT & TTS audio waveform renderer
│   ├── crm_service.py       # Lead, campaign, and call context storage
│   └── campaign_service.py  # Batch voice campaign runner
├── utils/                   # Models & Constants
│   ├── models.py            # Pydantic data models
│   └── config.py            # Knowledge base, calendar slots & default leads
├── tests/                   # Automated unit test suite
│   ├── test_models.py
│   ├── test_agents.py
│   └── test_services.py
├── requirements.txt         # Project dependencies
└── README.md                # Project documentation
```

---

## 🚀 Quickstart Guide

### 1. Installation

Clone the repository and install required packages:

```bash
pip install -r requirements.txt
```

### 2. Run the Streamlit Dashboard

Launch the application using Streamlit:

```bash
streamlit run app.py
```

Open your browser at `http://localhost:8501`.

### 3. API Key Configuration (Optional)
- By default, CallIQ runs in **Local Agent Mode** without needing external API keys.
- You can optionally enter an `OpenAI API Key` in the Streamlit sidebar to enable real-time GPT-driven voice agent responses.

---

## 🖥 Dashboard Feature Guide

### 🚀 Campaign Management
- Upload prospect lists via CSV (`name`, `company`, `position`, `email`, `phone`).
- Configure campaign value propositions and target audience parameters.
- Trigger batch multi-agent voice campaign simulations with real-time progress indicators.

### 📞 Live Call Simulator
- Interact with CallIQ in a turn-by-turn interactive voice/chat interface.
- Observe real-time agent handoffs (**Sales Agent** ➔ **Objection Handler** ➔ **Qualification Agent** ➔ **Meeting Booker**).
- Track active agent status badges, live speech stream waveforms, and updated prospect BANT cards in real time.

### 📊 Call Analytics & CRM View
- Monitor overall campaign performance metrics: Total Leads, Calls Initiated, Meetings Booked, Conversion Rate, and Lead Score Distribution.
- Filter and search prospect records.
- Inspect full turn-by-turn call transcripts alongside AI-generated summaries, key insights, and action items.

---

## 🧪 Running Tests

Execute the automated test suite with `pytest`:

```bash
python3 -m pytest -v
```

---

## 🛡 Compliance & Fallback Mechanisms
- **Voice Pipeline Mock**: Includes simulated audio stream visualizers allowing full UI verification on standard hardware without paid telephony dependencies.
- **Offline Fallback Engine**: If no LLM key is supplied or network requests fail, the built-in smart agent fallback engine ensures uninterrupted multi-agent operation.
