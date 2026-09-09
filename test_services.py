from services.crm_service import CRMService
from services.campaign_service import CampaignService
from services.llm_service import LLMService
from services.voice_service import VoiceService

def test_llm_service_fallback():
    llm = LLMService()
    res = llm.generate("Test prompt")
    assert len(res) > 0

def test_voice_service():
    voice = VoiceService()
    html = voice.text_to_speech_audio_html("Testing audio output", "Sales Agent")
    assert "Testing audio output" in html
    assert "Sales Agent" in html

def test_crm_and_campaign_services():
    crm = CRMService()
    campaigns = crm.get_all_campaigns()
    assert len(campaigns) > 0

    camp = campaigns[0]
    campaign_svc = CampaignService(crm)
    results = campaign_svc.run_batch_campaign(camp.id)

    assert len(results) == len(camp.leads)
    
    analytics = crm.get_analytics_summary()
    assert analytics["total_calls"] == len(camp.leads)
    assert analytics["total_leads"] == len(crm.get_all_leads())
