import re
import os
import time
import subprocess
from engine.agent_orchestrator import agent_orchestrator
from engine.features import detect_emotion, get_daily_briefing, ai_time_machine, dream_mode_cleanup, goal_engine_status, speak_python_tts, future_career_simulation, continuous_learning_observer, take_screenshot, open_application, close_application, type_text, get_system_telemetry, search_web_query, media_control

_last_query = ""
_last_query_time = 0.0

def execute_command(query: str, persona: str = "Jarvis", user_name: str = "Parth", assistant_name: str = "Jarvis"):
    global _last_query, _last_query_time
    query_lower = query.lower().strip()
    now_time = time.time()

    # Deduplicate duplicate command execution within 2.0s
    if query_lower == _last_query and (now_time - _last_query_time < 2.0) and query_lower not in ["stop", "quiet", "silence", "pause"]:
        print(f"[Command Engine]: Backend deduplicated query: '{query}'")
        return {
            "response": "",
            "action": "duplicate_suppressed",
            "emotion": {"emotion": "neutral", "confidence": 1.0}
        }
    _last_query = query_lower
    _last_query_time = now_time

    u_name = user_name if user_name else "Parth"
    a_name = assistant_name if assistant_name else "Jarvis"

    
    # Instant Stop / Interruption filter
    if query_lower in ["stop", "quiet", "silence", "shut up", "pause", "cancel"]:
        return {
            "response": "",
            "action": "stop",
            "emotion": {"emotion": "neutral", "confidence": 1.0}
        }

    # Emotion detection check
    emotion_info = detect_emotion(query)

    res = None

    # System Health Telemetry Trigger
    if any(k in query_lower for k in ["system status", "system health", "cpu usage", "ram usage", "battery level", "battery status", "telemetry", "pc status"]):
        tele = get_system_telemetry()
        res = {
            "response": tele.get("response", "System operating optimally."),
            "action": "telemetry",
            "telemetry": tele,
            "emotion": emotion_info
        }
    # OS Media & Volume Controls Trigger
    elif any(k in query_lower for k in ["play music", "pause music", "next track", "previous track", "volume up", "volume down", "mute", "unmute", "louder", "quieter"]):
        media_res = media_control(query)
        res = {
            "response": media_res.get("response", "Media action executed."),
            "action": "media_control",
            "media": media_res,
            "emotion": emotion_info
        }
    # Web & Video Search Trigger
    elif query_lower.startswith("search ") or query_lower.startswith("google ") or query_lower.startswith("youtube "):
        search_res = search_web_query(query)
        res = {
            "response": search_res.get("response", "Performing web search."),
            "action": "search_web",
            "search": search_res,
            "emotion": emotion_info
        }
    # Sleep / Close / Standby Voice Triggers
    elif query_lower in ["sleep", "go to sleep", "standby", "stop working", "goodnight", "sleep nova"]:
        res = {
            "response": f"Going to standby sleep mode, {u_name}. Say {a_name} whenever you need me.",
            "action": "sleep",
            "emotion": emotion_info
        }
    # Direct Wake Word / Greeting triggers
    elif query_lower in ["nova", "hey nova", "ok nova", "hi nova", "wake up", "echo", "jarvis", "computer", "wake up nova", a_name.lower(), f"hey {a_name.lower()}", f"hi {a_name.lower()}"]:
        res = {
            "response": f"Online and listening, {u_name}. I am {a_name}. How can I help you?",
            "action": "wake_up",
            "emotion": emotion_info
        }

    # Screenshot Trigger
    elif any(k in query_lower for k in ["take screenshot", "capture screen", "screenshot", "take a screenshot"]):
        shot_res = take_screenshot()
        res = {
            "response": shot_res.get("response", "Screenshot captured."),
            "action": "screenshot",
            "screenshot": shot_res,
            "emotion": emotion_info
        }
    # Close Application Trigger
    elif (query_lower.startswith("close ") or query_lower.startswith("exit ") or query_lower.startswith("kill ") or query_lower.startswith("terminate ") or query_lower.startswith("shut ") or query_lower.startswith("turn off ")) and not query_lower.endswith("mode"):
        close_res = close_application(query)
        res = {
            "response": close_res.get("response", f"Closed application."),
            "action": "close_app",
            "emotion": emotion_info
        }
    # Dynamic Open Application Trigger
    elif query_lower.startswith("open ") or query_lower.startswith("launch ") or query_lower.startswith("start ") or query_lower.startswith("run ") or query_lower in ["notepad", "calculator", "calc", "chrome", "edge", "word", "excel", "vscode", "paint", "spotify", "task manager", "control panel", "terminal", "cmd", "snipping tool", "settings"]:
        app_res = open_application(query)
        res = {
            "response": app_res.get("response", f"Opening application."),
            "action": "open_app",
            "emotion": emotion_info
        }

    # Automated Text Typing Trigger
    elif query_lower.startswith("write ") or query_lower.startswith("type "):
        type_res = type_text(query)
        res = {
            "response": type_res.get("response", "Typed text."),
            "action": "type_text",
            "type_data": type_res,
            "emotion": emotion_info
        }

    elif "daily briefing" in query_lower or "good morning" in query_lower:
        briefing = get_daily_briefing()
        res = {
            "response": f"{briefing['greeting']} Weather: {briefing['weather']}. Tasks: {', '.join(briefing['tasks'])}.",
            "briefing": briefing,
            "emotion": emotion_info
        }
    elif "time machine" in query_lower:
        tm_data = ai_time_machine()
        res = {
            "response": "AI Time Machine activated. Reconstructed Friday 3:00 PM session state.",
            "time_machine": tm_data,
            "emotion": emotion_info
        }
    elif "dream mode" in query_lower or "clean files" in query_lower:
        dm_data = dream_mode_cleanup()
        res = {
            "response": "Dream Mode background maintenance finished. Download folder clean and knowledge graph indexed.",
            "dream_mode": dm_data,
            "emotion": emotion_info
        }
    elif "goals" in query_lower or "goal engine" in query_lower:
        goals = goal_engine_status()
        res = {
            "response": "Goal Engine status loaded. All primary OS goals are at 100% completion.",
            "goals": goals,
            "emotion": emotion_info
        }
    else:
        res = agent_orchestrator.process_query(query, persona)
        res["emotion"] = emotion_info

    return res