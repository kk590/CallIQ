import streamlit as st
import pandas as pd
import uuid
import time
from datetime import datetime

from utils.models import Lead, Campaign, CallContext, Message, AgentRole, LeadScore
from utils.config import DEFAULT_MOCK_LEADS, AVAILABLE_CALENDAR_SLOTS
from services.crm_service import CRMService
from services.campaign_service import CampaignService
from services.llm_service import LLMService
from services.voice_service import VoiceService

# Page configuration
st.set_page_config(
    page_title="CallIQ • Multi-Agent AI Sales Voice Platform",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS styling for polished enterprise look
st.markdown("""
<style>
    /* Dark enterprise theme adjustments */
    .stApp {
        background-color: #0F172A;
        color: #F8FAFC;
    }
    .stMetric {
        background: #1E293B;
        border: 1px solid #334155;
        padding: 12px 16px;
        border-radius: 8px;
    }
    .agent-badge {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 12px;
        font-weight: 600;
        font-size: 0.8rem;
        margin-bottom: 6px;
    }
    .badge-sales { background-color: #1E40AF; color: #DBEAFE; }
    .badge-objection { background-color: #991B1B; color: #FEE2E2; }
    .badge-qualification { background-color: #854D0E; color: #FEF08A; }
    .badge-meeting { background-color: #166534; color: #DCFCE7; }
    .badge-crm { background-color: #581C87; color: #F3E8FF; }
    .badge-user { background-color: #334155; color: #E2E8F0; }
    
    .chat-bubble {
        padding: 12px 16px;
        border-radius: 10px;
        margin-bottom: 10px;
        line-height: 1.5;
    }
    .chat-user {
        background-color: #1E293B;
        border: 1px solid #475569;
        margin-left: 20%;
    }
    .chat-agent {
        background-color: #0F2744;
        border: 1px solid #1D4ED8;
        margin-right: 20%;
    }
</style>
""", unsafe_allow_html=True)

# Initialize Session State
if "crm_service" not in st.session_state:
    st.session_state.crm_service = CRMService()

if "llm_service" not in st.session_state:
    st.session_state.llm_service = LLMService()

if "voice_service" not in st.session_state:
    st.session_state.voice_service = VoiceService()

if "campaign_service" not in st.session_state:
    st.session_state.campaign_service = CampaignService(
        st.session_state.crm_service, 
        st.session_state.llm_service
    )

if "active_sim_context" not in st.session_state:
    default_lead = st.session_state.crm_service.get_all_leads()[0]
    default_campaign = st.session_state.crm_service.get_all_campaigns()[0]
    st.session_state.active_sim_context = CallContext(
        call_id=f"sim_{uuid.uuid4().hex[:6]}",
        lead=default_lead,
        campaign=default_campaign,
        active_agent=AgentRole.SALES
    )
    st.session_state.active_sim_context.transcript.append(
        Message(
            sender=AgentRole.SALES.value,
            content=f"Hi {default_lead.name}! I'm calling from CallIQ regarding how we help {default_lead.company} automate outbound calls. Do you have two minutes to chat?",
            agent_role=AgentRole.SALES
        )
    )

# Sidebar Configuration
st.sidebar.title("🎙️ CallIQ Platform")
st.sidebar.caption("Multi-Agent AI Voice Sales Engine")

api_key_input = st.sidebar.text_input("OpenAI API Key (Optional)", type="password", help="If provided, enables real-time GPT responses. Otherwise runs on high-fidelity offline heuristic agent engine.")
if api_key_input:
    st.session_state.llm_service = LLMService(api_key=api_key_input)
    st.session_state.campaign_service.llm_service = st.session_state.llm_service
    st.sidebar.success("OpenAI Key Configured!")
else:
    st.sidebar.info("Running in local mock agent engine mode.")

navigation_choice = st.sidebar.radio(
    "Select View",
    ["🚀 Campaign Management", "📞 Live Call Simulator", "📊 Analytics & CRM View"]
)

def get_badge_html(role_name: str) -> str:
    badge_class = "badge-sales"
    if AgentRole.OBJECTION.value in role_name:
        badge_class = "badge-objection"
    elif AgentRole.QUALIFICATION.value in role_name:
        badge_class = "badge-qualification"
    elif AgentRole.MEETING.value in role_name:
        badge_class = "badge-meeting"
    elif AgentRole.CRM.value in role_name:
        badge_class = "badge-crm"
    elif role_name == "User":
        badge_class = "badge-user"
    return f'<span class="agent-badge {badge_class}">{role_name}</span>'

# ==========================================
# PAGE 1: CAMPAIGN MANAGEMENT
# ==========================================
if navigation_choice == "🚀 Campaign Management":
    st.header("🚀 Outbound Campaign Management")
    st.write("Configure target campaigns, upload prospect CSV lists, and trigger automated multi-agent batch call workflows.")

    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("1. Campaign Configuration")
        campaign_name = st.text_input("Campaign Name", value="Q4 Enterprise Tech Outreach")
        product_name = st.text_input("Product / Service Name", value="CallIQ Voice AI Platform")
        target_audience = st.text_input("Target Audience", value="VPs of Sales, CROs, Tech Directors")
        val_prop = st.text_area(
            "Value Proposition & Script Focus", 
            value="Automates cold outbound calling with real-time multi-agent intelligence, driving 3x higher meeting conversions."
        )

        st.subheader("2. Prospect Leads Upload")
        uploaded_file = st.file_uploader("Upload Prospect CSV (Columns: name, company, position, email, phone)", type=["csv"])

        if uploaded_file is not None:
            try:
                df_upload = pd.read_csv(uploaded_file)
                st.dataframe(df_upload.head(), use_container_width=True)
                if st.button("Import Uploaded Leads into Campaign"):
                    imported_count = 0
                    imported_leads = []
                    for idx, row in df_upload.iterrows():
                        new_lead = Lead(
                            id=f"lead_up_{idx}_{uuid.uuid4().hex[:4]}",
                            name=str(row.get("name", f"Prospect {idx}")),
                            company=str(row.get("company", "Company Inc")),
                            position=str(row.get("position", "Manager")),
                            email=str(row.get("email", f"user{idx}@example.com")),
                            phone=str(row.get("phone", "+1 555-0100"))
                        )
                        st.session_state.crm_service.add_lead(new_lead)
                        imported_leads.append(new_lead)
                        imported_count += 1
                    
                    new_campaign = Campaign(
                        id=f"camp_{uuid.uuid4().hex[:6]}",
                        name=campaign_name,
                        product_name=product_name,
                        target_audience=target_audience,
                        value_proposition=val_prop,
                        leads=imported_leads
                    )
                    st.session_state.crm_service.add_campaign(new_campaign)
                    st.success(f"Successfully imported {imported_count} leads into campaign '{campaign_name}'!")
            except Exception as e:
                st.error(f"Error parsing CSV file: {e}")

    with col2:
        st.subheader("3. Active Campaigns & Batch Runner")
        all_campaigns = st.session_state.crm_service.get_all_campaigns()
        
        selected_camp_id = st.selectbox(
            "Select Campaign to Run", 
            options=[c.id for c in all_campaigns],
            format_func=lambda cid: next(c.name for c in all_campaigns if c.id == cid)
        )

        curr_campaign = next(c for c in all_campaigns if c.id == selected_camp_id)

        st.write(f"**Target Audience:** {curr_campaign.target_audience}")
        st.write(f"**Total Campaign Leads:** {len(curr_campaign.leads)}")
        st.write(f"**Calls Initiated:** {curr_campaign.total_calls}")
        st.write(f"**Meetings Booked:** {curr_campaign.meetings_booked}")

        st.subheader("Leads Preview")
        lead_data = [
            {
                "ID": l.id,
                "Name": l.name,
                "Company": l.company,
                "Position": l.position,
                "Score": l.lead_score.value,
                "Status": l.status
            }
            for l in curr_campaign.leads
        ]
        st.dataframe(pd.DataFrame(lead_data), use_container_width=True)

        if st.button("🔥 Run Batch Multi-Agent Voice Simulation", type="primary", use_container_width=True):
            progress_bar = st.progress(0)
            status_text = st.empty()

            def update_progress(pct: float, msg: str):
                progress_bar.progress(pct)
                status_text.write(f"⚡ **[Active Call Agent System]** {msg}")

            completed = st.session_state.campaign_service.run_batch_campaign(
                curr_campaign.id, 
                progress_callback=update_progress
            )
            st.success(f"Batch Simulation Complete! Executed {len(completed)} automated voice calls across multi-agent floor.")
            st.rerun()

# ==========================================
# PAGE 2: LIVE CALL SIMULATOR
# ==========================================
elif navigation_choice == "📞 Live Call Simulator":
    st.header("📞 Interactive Multi-Agent Voice Call Simulator")
    st.write("Simulate a live phone conversation. Watch how the **Conversation Orchestrator** dynamically routes each turn to specialized agents.")

    crm_leads = st.session_state.crm_service.get_all_leads()
    all_campaigns = st.session_state.crm_service.get_all_campaigns()

    ctrl_col1, ctrl_col2, ctrl_col3 = st.columns([2, 2, 1])
    with ctrl_col1:
        sel_lead_id = st.selectbox(
            "Target Prospect Lead",
            options=[l.id for l in crm_leads],
            format_func=lambda lid: f"{next(l.name for l in crm_leads if l.id == lid)} ({next(l.company for l in crm_leads if l.id == lid)})"
        )
    with ctrl_col2:
        sel_camp_id = st.selectbox(
            "Campaign Context",
            options=[c.id for c in all_campaigns],
            format_func=lambda cid: next(c.name for c in all_campaigns if c.id == cid)
        )
    with ctrl_col3:
        st.write("")
        st.write("")
        if st.button("🔄 Reset Call Session"):
            lead_obj = next(l for l in crm_leads if l.id == sel_lead_id)
            camp_obj = next(c for c in all_campaigns if c.id == sel_camp_id)
            st.session_state.active_sim_context = CallContext(
                call_id=f"sim_{uuid.uuid4().hex[:6]}",
                lead=lead_obj,
                campaign=camp_obj,
                active_agent=AgentRole.SALES
            )
            st.session_state.active_sim_context.transcript.append(
                Message(
                    sender=AgentRole.SALES.value,
                    content=f"Hi {lead_obj.name}! I'm calling from CallIQ regarding how we help {lead_obj.company} automate outbound voice calls. Do you have two minutes to talk?",
                    agent_role=AgentRole.SALES
                )
            )
            st.rerun()

    context: CallContext = st.session_state.active_sim_context

    sim_col1, sim_col2 = st.columns([2, 1])

    with sim_col1:
        st.subheader("Live Call Audio Stream & Transcript")

        latest_msg = context.transcript[-1] if context.transcript else None
        if latest_msg and latest_msg.sender != "User":
            audio_html = st.session_state.voice_service.text_to_speech_audio_html(
                latest_msg.content, 
                latest_msg.sender
            )
            st.markdown(audio_html, unsafe_allow_html=True)

        transcript_container = st.container(height=380)
        with transcript_container:
            for msg in context.transcript:
                badge = get_badge_html(msg.sender)
                align_class = "chat-user" if msg.sender == "User" else "chat-agent"
                st.markdown(
                    f"""
                    <div class="chat-bubble {align_class}">
                        <div>{badge} <span style="font-size:0.75rem; color:#94A3B8;">{msg.timestamp.strftime('%H:%M:%S')}</span></div>
                        <div style="margin-top:4px;">{msg.content}</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        st.subheader("Your Input (Prospect Voice/Text)")
        
        st.caption("Quick Test Prompts:")
        q1, q2, q3, q4 = st.columns(4)
        preset_prompt = None
        if q1.button("💰 Ask Pricing"):
            preset_prompt = "How much does CallIQ cost compared to Gong or Outreach?"
        if q2.button("⏱️ State Budget/Timeline"):
            preset_prompt = "We have $30k budget and need this deployed next month. Are you SOC2 compliant?"
        if q3.button("📅 Schedule Demo"):
            preset_prompt = "Let's book a demo for tomorrow at 2:00 PM EST."
        if q4.button("👋 Goodbye"):
            preset_prompt = "Thanks for all the info. Send over the summary email. Bye!"

        user_text_input = st.chat_input("Type your response or select a test prompt above...")
        final_input = preset_prompt or user_text_input

        if final_input:
            context.transcript.append(Message(sender="User", content=final_input))

            orchestrator = st.session_state.campaign_service.orchestrator
            target_role = orchestrator.route_turn(final_input, context, st.session_state.llm_service)
            context.previous_agent = context.active_agent
            context.active_agent = target_role

            active_agent_obj = st.session_state.campaign_service.agents[target_role]
            agent_response, metadata = active_agent_obj.process_turn(final_input, context, st.session_state.llm_service)

            context.transcript.append(
                Message(
                    sender=target_role.value,
                    content=agent_response,
                    agent_role=target_role,
                    intent=metadata.get("action") or metadata.get("objection_category")
                )
            )

            st.session_state.crm_service.save_call_context(context)
            st.rerun()

    with sim_col2:
        st.subheader("⚡ Active Multi-Agent Context")

        active_role_str = context.active_agent.value if isinstance(context.active_agent, AgentRole) else str(context.active_agent)
        st.markdown(f"**Currently Active Agent:**")
        st.markdown(get_badge_html(active_role_str), unsafe_allow_html=True)
        st.markdown(f"**Previous Agent:** `{context.previous_agent.value if context.previous_agent else 'None'}`")

        st.divider()

        st.subheader("📋 Prospect CRM Card")
        st.write(f"**Name:** {context.lead.name}")
        st.write(f"**Company:** {context.lead.company}")
        st.write(f"**Position:** {context.lead.position}")
        st.write(f"**Email:** {context.lead.email}")

        st.divider()

        st.subheader("📊 Live BANT Qualification")
        st.metric("Lead Score", context.lead.lead_score.value)
        st.write(f"**Budget:** {context.qualification.budget}")
        st.write(f"**Authority:** {context.qualification.authority}")
        st.write(f"**Need:** {context.qualification.need}")
        st.write(f"**Timeline:** {context.qualification.timeline}")

        st.divider()

        st.subheader("📅 Meeting Booking Status")
        if context.meeting.is_scheduled:
            st.success(f"✅ Demo Scheduled: {context.meeting.scheduled_time}")
        else:
            st.info("⌛ No meeting scheduled yet.")

# ==========================================
# PAGE 3: ANALYTICS & CRM VIEW
# ==========================================
elif navigation_choice == "📊 Analytics & CRM View":
    st.header("📊 Call Analytics & CRM View")
    st.write("Comprehensive insights into campaign performance, lead qualification distribution, and complete conversation transcripts.")

    metrics = st.session_state.crm_service.get_analytics_summary()

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Prospects / Leads", metrics["total_leads"])
    m2.metric("Calls Initiated", metrics["total_calls"])
    m3.metric("Meetings Booked", metrics["meetings_booked"])
    m4.metric("Conversion Rate", f"{metrics['conversion_rate']}%")

    st.divider()

    col_chart, col_leads = st.columns([1, 2])

    with col_chart:
        st.subheader("Lead Qualification Breakdown")
        scores_df = pd.DataFrame(
            list(metrics["lead_scores"].items()),
            columns=["Lead Score", "Count"]
        )
        st.bar_chart(scores_df.set_index("Lead Score"))

    with col_leads:
        st.subheader("Prospect Lead Database")
        all_leads = st.session_state.crm_service.get_all_leads()
        
        search_term = st.text_input("🔍 Search Leads by Name or Company", value="")
        filtered_leads = [
            l for l in all_leads 
            if search_term.lower() in l.name.lower() or search_term.lower() in l.company.lower()
        ]

        lead_records = []
        for l in filtered_leads:
            mtg_status = f"✅ {l.meeting.scheduled_time}" if l.meeting and l.meeting.is_scheduled else "❌ None"
            lead_records.append({
                "Lead ID": l.id,
                "Name": l.name,
                "Company": l.company,
                "Position": l.position,
                "Score": l.lead_score.value,
                "Status": l.status,
                "Meeting": mtg_status
            })

        st.dataframe(pd.DataFrame(lead_records), use_container_width=True)

    st.divider()

    st.subheader("📑 Call Transcript & AI Summary Inspector")
    call_contexts = st.session_state.crm_service.get_call_contexts()

    if not call_contexts:
        st.info("No completed calls yet. Run a batch campaign or simulate a live call to inspect transcripts!")
    else:
        call_ids = [c.call_id for c in call_contexts]
        selected_call_id = st.selectbox(
            "Select Call Session to Inspect",
            options=call_ids,
            format_func=lambda cid: f"{cid} • {next(c.lead.name for c in call_contexts if c.call_id == cid)} ({next(c.lead.company for c in call_contexts if c.call_id == cid)})"
        )

        selected_ctx = next(c for c in call_contexts if c.call_id == selected_call_id)

        insp_col1, insp_col2 = st.columns([2, 1])

        with insp_col1:
            st.write(f"### Transcript for Call `{selected_ctx.call_id}`")
            for msg in selected_ctx.transcript:
                badge = get_badge_html(msg.sender)
                st.markdown(f"{badge} **{msg.sender}**: {msg.content}")

        with insp_col2:
            st.write("### AI CRM Summary & Insights")
            if selected_ctx.summary:
                st.write(f"**Summary:** {selected_ctx.summary.summary}")
                st.write("**Key Insights:**")
                for ki in selected_ctx.summary.key_insights:
                    st.markdown(f"- {ki}")
                st.write("**Action Items:**")
                for ai in selected_ctx.summary.action_items:
                    st.markdown(f"- {ai}")
            else:
                st.write(f"**Lead Score:** {selected_ctx.lead.lead_score.value}")
                st.write(f"**Meeting Booked:** {'Yes' if selected_ctx.meeting.is_scheduled else 'No'}")
