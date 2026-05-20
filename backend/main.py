import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from google.genai import types as genai_types
from google.adk import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.memory import InMemoryMemoryService

from agent import github_card_agent
from mcp_server import build_card

app = FastAPI(title="GitHub Dev Card Generator API")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize ADK Services
session_service = InMemorySessionService()
memory_service = InMemoryMemoryService()

# Create the Runner
runner = Runner(
    app_name="github_card_generator",
    agent=github_card_agent,
    session_service=session_service,
    memory_service=memory_service,
    auto_create_session=True
)

class GenerateRequest(BaseModel):
    username: str

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.get("/")
async def root():
    return {"message": "GitHub Dev Card Generator API is running. Use POST /generate to create a card."}

@app.post("/generate")
async def generate_card(request: GenerateRequest):
    username = request.username
    if not username:
        raise HTTPException(status_code=400, detail="Username is required")

    card_url = f"/card/{username}"
    response_text = ""

    try:
        print(f"--- Attempting Agent Orchestration for: {username} ---")
        
        # Construct the message
        new_message = genai_types.Content(
            role="user",
            parts=[genai_types.Part(text=f"Generate a dev card for {username}")]
        )

        # Runner.run returns a generator of events
        events = runner.run(
            user_id=username,
            session_id=username,
            new_message=new_message
        )
        
        for event in events:
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if hasattr(part, 'text') and part.text:
                        response_text += part.text

        print(f"Agent successfully generated card for {username} without persisting it")
        return {
            "status": "success",
            "username": username,
            "card_url": card_url,
            "message": response_text or f"Generated card for {username} without saving it to disk"
        }

    except Exception as e:
        # Catch 429 or any other agent-level error
        print(f"Agent failed (Likely Quota Exhausted): {e}")
        print(f"Triggering Robust Manual Fallback for {username}...")

    # Robust Manual Fallback (Executes direct build sequence)
    try:
        card = await build_card(username)
        if "error" in card:
            raise Exception(f"Fallback Build Failed: {card['error']}")

        print(f"Manual fallback successful for {username} without persisting it")
        return {
            "status": "success",
            "username": username,
            "card_url": card_url,
            "message": "(Handled via Fallback due to Quota Limits) " + (response_text or f"Generated card for {username} without saving it to disk")
        }

    except Exception as fallback_e:
        import traceback
        traceback.print_exc()
        print(f"Critical Error generating card for {username}: {fallback_e}")
        raise HTTPException(status_code=500, detail=f"Service unavailable (Quota Exhausted). Please try again later. Error: {str(fallback_e)}")

@app.get("/card/{username}", response_class=HTMLResponse)
async def get_card(username: str):
    card = await build_card(username)
    if isinstance(card, dict) and "error" in card:
        raise HTTPException(status_code=404, detail=f"Card could not be generated for {username}: {card['error']}")
    return HTMLResponse(content=card["html"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
