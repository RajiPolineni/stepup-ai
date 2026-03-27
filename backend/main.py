from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import os
from dotenv import load_dotenv

from orchestrator import Orchestrator
from session_store import create_session

load_dotenv()

app = FastAPI(title="StepUp AI Class")

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

orchestrator = Orchestrator()

class SubmitAnswerRequest(BaseModel):
    session_id: str
    answer: str

@app.post("/start-class")
async def start_class():
    session = create_session()
    response = orchestrator.start_class(session)
    return response

@app.post("/submit-answer")
async def submit_answer(request: SubmitAnswerRequest):
    response = orchestrator.process_answer(request.session_id, request.answer)
    if "error" in response:
        raise HTTPException(status_code=404, detail=response["error"])
    return response

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
