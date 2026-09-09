import base64
import html
from typing import Dict, Any, Optional

class VoiceService:
    def __init__(self, tts_voice: str = "en-US-Standard-A", mock_mode: bool = True):
        self.tts_voice = tts_voice
        self.mock_mode = mock_mode

    def speech_to_text(self, audio_data: bytes) -> str:
        """
        Simulates Speech-to-Text conversion from audio bytes.
        """
        if not audio_data:
            return ""
        return "Hi, I'm interested in learning how CallIQ handles sales objections and pricing."

    def text_to_speech_audio_html(self, text: str, agent_name: str = "CallIQ Agent") -> str:
        """
        Generates an HTML5 audio element or visual voice waveform preview badge
        for Streamlit rendering out-of-the-box.
        """
        escaped_text = html.escape(text)
        escaped_agent = html.escape(agent_name)

        html_code = f"""
        <div style="background-color: #1E222A; border-left: 4px solid #3B82F6; padding: 10px 14px; border-radius: 6px; margin: 8px 0; color: #E2E8F0;">
            <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 4px;">
                <span style="font-weight: 600; font-size: 0.85rem; color: #60A5FA; text-transform: uppercase; letter-spacing: 0.05em;">
                    🔊 Voice Output • {escaped_agent}
                </span>
                <span style="font-size: 0.75rem; background: #1E3A8A; color: #93C5FD; padding: 2px 8px; border-radius: 12px;">
                    0.4s Latency
                </span>
            </div>
            <div style="font-size: 0.95rem; line-height: 1.4; color: #F8FAFC;">
                "{escaped_text}"
            </div>
            <div style="display: flex; align-items: center; gap: 4px; margin-top: 8px;">
                <div style="width: 3px; height: 12px; background: #3B82F6; border-radius: 2px; animation: wave 1s infinite ease-in-out;"></div>
                <div style="width: 3px; height: 18px; background: #60A5FA; border-radius: 2px; animation: wave 1.2s infinite ease-in-out;"></div>
                <div style="width: 3px; height: 8px; background: #3B82F6; border-radius: 2px; animation: wave 0.8s infinite ease-in-out;"></div>
                <div style="width: 3px; height: 15px; background: #93C5FD; border-radius: 2px; animation: wave 1.1s infinite ease-in-out;"></div>
                <span style="font-size: 0.75rem; color: #94A3B8; margin-left: 6px;">Simulated Audio Stream Active</span>
            </div>
        </div>
        """
        return html_code
