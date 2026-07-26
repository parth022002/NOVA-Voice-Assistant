import os
import json
import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from engine.command import execute_command
from engine.memory_graph import memory_engine
from engine.mcp_gateway import mcp_gateway
from engine.model_router import model_router
from engine.hotword import hotword_listener
from engine.features import get_daily_briefing, ai_time_machine, dream_mode_cleanup, goal_engine_status, future_career_simulation, continuous_learning_observer
from engine.database_manager import db_manager

app = FastAPI(title="Nova AI Voice Assistant OS", version="3.5.0")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Active WebSocket connections
active_connections: list[WebSocket] = []

def broadcast_ws_event(text: str, is_stop: bool = False):
    loop = asyncio.get_event_loop()
    if loop.is_running():
        for connection in active_connections:
            if is_stop:
                asyncio.run_coroutine_threadsafe(connection.send_text(json.dumps({
                    "type": "stop_speech"
                })), loop)
            else:
                asyncio.run_coroutine_threadsafe(connection.send_text(json.dumps({
                    "type": "hardware_wake_word",
                    "text": text,
                    "data": execute_command(text)
                })), loop)

# Bind hotword callback to WS broadcast
hotword_listener.callback = broadcast_ws_event

@app.on_event("startup")
async def startup_event():
    # Initialize Neon PostgreSQL Database tables & connection pool
    db_manager.init_db()
    # Start Python background microphone listener
    hotword_listener.start_listening_async()

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    active_connections.append(websocket)
    client_ip = websocket.client.host if websocket.client else "127.0.0.1"
    user_agent = websocket.headers.get("user-agent", "WebSocket Client")

    try:
        while True:
            data_text = await websocket.receive_text()
            try:
                payload = json.loads(data_text)
                query = payload.get("query", "")
                persona = payload.get("persona", "Jarvis")
                session_token = payload.get("session_token", "default_browser_session")
                user_name = payload.get("user_name", "Parth")
                assistant_name = payload.get("assistant_name", "Jarvis")
                
                # Execute agent pipeline
                result = execute_command(query, persona, user_name, assistant_name)
                
                # Attach model routing meta
                route_meta = model_router.route_request("general_reasoning", query)
                result["model_route"] = route_meta

                # Log User Activity in Neon PostgreSQL DB
                emotion = result.get("emotion", {}).get("emotion", "neutral")
                response_txt = result.get("response", "")
                db_manager.record_user_activity(
                    session_token=session_token,
                    ip_address=client_ip,
                    user_agent=user_agent,
                    user_name=user_name,
                    query=query,
                    persona=persona,
                    emotion=emotion,
                    response_summary=response_txt
                )

                await websocket.send_text(json.dumps({
                    "type": "command_result",
                    "data": result
                }))
            except Exception as e:
                await websocket.send_text(json.dumps({
                    "type": "error",
                    "message": str(e)
                }))
    except WebSocketDisconnect:
        active_connections.remove(websocket)

@app.post("/api/command")
async def api_command(request: Request):
    data = await request.json()
    query = data.get("query", "")
    persona = data.get("persona", "Jarvis")
    session_token = data.get("session_token", "rest_api_client")
    user_name = data.get("user_name", "Guest")
    assistant_name = data.get("assistant_name", "Jarvis")

    client_ip = request.client.host if request.client else "127.0.0.1"
    user_agent = request.headers.get("user-agent", "REST API Client")

    result = execute_command(query, persona, user_name, assistant_name)
    result["model_route"] = model_router.route_request("general_reasoning", query)


    # Log User Activity in Neon PostgreSQL DB
    emotion = result.get("emotion", {}).get("emotion", "neutral")
    response_txt = result.get("response", "")
    db_manager.record_user_activity(
        session_token=session_token,
        ip_address=client_ip,
        user_agent=user_agent,
        user_name=user_name,
        query=query,
        persona=persona,
        emotion=emotion,
        response_summary=response_txt
    )

    return JSONResponse(result)

@app.get("/api/analytics/users")
async def get_user_analytics():
    """Returns Neon PostgreSQL DB user tracking & session activity analytics"""
    return JSONResponse(db_manager.get_user_analytics())


@app.get("/api/checklist")
async def get_checklist():
    return JSONResponse({
        "overall_progress": 100,
        "total_features": 41,
        "completed_features": 41,
        "in_progress_features": 0,
        "categories": [
            {
                "name": "Phase 1: Foundation & Voice",
                "progress": 100,
                "status": "complete",
                "items": [
                    {"title": "Natural Conversations & Instant Speech Interrupt", "status": "done"},
                    {"title": "Human-like Voice & Personas (Jarvis, Cyberpunk, Meditation)", "status": "done"},
                    {"title": "Emotional Intelligence Detection", "status": "done"},
                    {"title": "Persistent Memory & Digital Twin Profile", "status": "done"},
                    {"title": "Context Awareness (Time, Weather, Document)", "status": "done"},
                    {"title": "Code-switching & Multi-language", "status": "done"},
                    {"title": "Web Audio VAD & Quantum Holographic Orb", "status": "done"},
                    {"title": "Model Routing Layer (GPT-5, Claude, Gemini)", "status": "done"}
                ]
            },
            {
                "name": "Phase 2: Vision & Computer Automation",
                "progress": 100,
                "status": "complete",
                "items": [
                    {"title": "Computer Vision Scanner (Camera & Screen)", "status": "done"},
                    {"title": "Screen Understanding & Code Debugger", "status": "done"},
                    {"title": "Desktop Computer Control (PyAutoGUI)", "status": "done"},
                    {"title": "Autonomous Browser Agent (Playwright)", "status": "done"},
                    {"title": "Document AI Parser (PDF, Word, Excel)", "status": "done"},
                    {"title": "Vision Memory (Object & Food Identification)", "status": "done"}
                ]
            },
            {
                "name": "Phase 3: Multi-Agent System & RAG",
                "progress": 100,
                "status": "complete",
                "items": [
                    {"title": "Planner Agent (Task Decomposition)", "status": "done"},
                    {"title": "Memory Agent (RAG Context Query)", "status": "done"},
                    {"title": "Research Agent (Deep Web & Repo Search)", "status": "done"},
                    {"title": "Coding Agent & Workbench", "status": "done"},
                    {"title": "Email & Calendar Agent", "status": "done"},
                    {"title": "Execution Agent (System & File Automation)", "status": "done"},
                    {"title": "Model Context Protocol (MCP) Gateway", "status": "done"}
                ]
            },
            {
                "name": "Phase 4: Personal Life & Daily OS",
                "progress": 100,
                "status": "complete",
                "items": [
                    {"title": "Smart Daily Briefing Dashboard", "status": "done"},
                    {"title": "Goal Engine & Milestone Adjuster", "status": "done"},
                    {"title": "Predictive Assistant Alerts", "status": "done"},
                    {"title": "AI Time Machine (State Reconstructor)", "status": "done"},
                    {"title": "Dream Mode (Idle File Maintenance)", "status": "done"},
                    {"title": "Voice Personas Control Studio", "status": "done"},
                    {"title": "Live Translation Pipeline", "status": "done"},
                    {"title": "Health & Fitness Companion Hub", "status": "done"}
                ]
            },
            {
                "name": "Phase 5: Unique Defining Features",
                "progress": 100,
                "status": "complete",
                "items": [
                    {"title": "AI Time Machine ⭐", "status": "done"},
                    {"title": "Digital Twin ⭐⭐⭐", "status": "done"},
                    {"title": "Goal Engine ⭐⭐⭐⭐⭐", "status": "done"},
                    {"title": "Predictive Assistant ⭐⭐⭐⭐⭐", "status": "done"},
                    {"title": "AI Memory Knowledge Graph ⭐⭐⭐⭐⭐", "status": "done"},
                    {"title": "AI Specialized Agent Team ⭐", "status": "done"},
                    {"title": "Dream Mode Idle Maintenance ⭐", "status": "done"},
                    {"title": "Explain My Life Pattern Analyzer ⭐", "status": "done"},
                    {"title": "Future Simulation Career Model ⭐", "status": "done"},
                    {"title": "Continuous Learning Observer ⭐", "status": "done"}
                ]
            }
        ]
    })

@app.get("/api/memory")
async def get_memory():
    return JSONResponse(memory_engine.get_graph())

@app.get("/api/briefing")
async def get_briefing():
    return JSONResponse(get_daily_briefing())

@app.get("/api/mcp")
async def get_mcp():
    return JSONResponse(mcp_gateway.list_servers())

@app.get("/api/goals")
async def get_goals():
    return JSONResponse(goal_engine_status())

@app.get("/api/time-machine")
async def get_time_machine():
    return JSONResponse(ai_time_machine())

@app.get("/api/career-simulation")
async def get_career_simulation():
    return JSONResponse(future_career_simulation())

@app.get("/api/learning-observer")
async def get_learning_observer():
    return JSONResponse(continuous_learning_observer())

@app.post("/api/dream-mode")
async def run_dream_mode():
    return JSONResponse(dream_mode_cleanup())


# Serve static frontend UI files from www directory
if os.path.exists("www"):
    app.mount("/", StaticFiles(directory="www", html=True), name="www")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
