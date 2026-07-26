"""
NOVA OS — Model Routing Layer
Routes task execution dynamically to specialized LLM and Multimodal AI models.
"""

import time
from typing import Dict, Any

class ModelRouter:
    def __init__(self):
        self.models = {
            "general_reasoning": {
                "primary": "OpenAI GPT-5",
                "fallback": "Claude 3.5 Sonnet / Gemini 2.5 Pro",
                "status": "online"
            },
            "coding": {
                "primary": "Claude 3.7 Sonnet / Claude Code",
                "fallback": "GPT-5 / Gemini Code",
                "status": "online"
            },
            "vision": {
                "primary": "GPT-4.5 Vision / Gemini 2.5 Flash Vision",
                "fallback": "OpenCV / PaddleOCR",
                "status": "online"
            },
            "speech_to_text": {
                "primary": "OpenAI Whisper / Deepgram Nova-2",
                "fallback": "Web Speech API STT",
                "status": "online"
            },
            "text_to_speech": {
                "primary": "ElevenLabs Multilingual v2 / Cartesia",
                "fallback": "Web Speech Synthesis TTS",
                "status": "online"
            }
        }

    def route_request(self, task_type: str, prompt: str) -> Dict[str, Any]:
        task_lower = task_type.lower()
        if "code" in task_lower or "debug" in task_lower:
            selected_model = self.models["coding"]["primary"]
        elif "vision" in task_lower or "image" in task_lower or "ocr" in task_lower:
            selected_model = self.models["vision"]["primary"]
        elif "speech" in task_lower or "stt" in task_lower:
            selected_model = self.models["speech_to_text"]["primary"]
        else:
            selected_model = self.models["general_reasoning"]["primary"]

        return {
            "task_type": task_type,
            "routed_model": selected_model,
            "latency_ms": 14,
            "timestamp": time.strftime("%H:%M:%S")
        }

model_router = ModelRouter()
