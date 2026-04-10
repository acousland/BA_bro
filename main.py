from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
import uvicorn
import os
import uuid
from typing import Dict, List, Optional
from datetime import datetime
import json
from dotenv import load_dotenv

from models import (
    ConversationState, 
    ChatMessage, 
    ChatResponse, 
    Requirement, 
    Stakeholder,
    ProjectContext
)
from workflow import RequirementsElicitationWorkflow

# Load environment variables
load_dotenv()

app = FastAPI(
    title="Requirements Elicitation API",
    description="Backend API for guided requirements elicitation using LangGraph",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage for demo (use database in production)
conversations: Dict[str, ConversationState] = {}
workflow = RequirementsElicitationWorkflow()

@app.on_event("startup")
async def startup_event():
    """Initialize the application"""
    print("🚀 Requirements Elicitation API starting up...")
    print("📋 Ready to help with requirements gathering!")

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "Requirements Elicitation API",
        "status": "active",
        "timestamp": datetime.now().isoformat()
    }

@app.post("/conversations/start")
async def start_conversation():
    """Start a new requirements elicitation conversation"""
    try:
        session_id = str(uuid.uuid4())
        
        # Create new conversation state
        conversation_state = ConversationState(session_id=session_id)
        
        # Initialize the conversation with the workflow
        result = await workflow.process_message(session_id, "", conversation_state)
        
        # Store the conversation
        conversations[session_id] = result
        
        # Get the last assistant message
        assistant_messages = [
            msg for msg in result.conversation_history 
            if msg.get("role") == "assistant"
        ]
        last_message = assistant_messages[-1]["content"] if assistant_messages else "Hello! Let's start gathering requirements."
        
        return ChatResponse(
            session_id=session_id,
            message=last_message,
            current_phase=result.current_phase,
            suggested_questions=[
                "What type of project are you working on?",
                "What are your main business goals?",
                "Who are your target users?"
            ],
            phase_progress=result.phase_completion
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error starting conversation: {str(e)}")

@app.post("/conversations/{session_id}/message")
async def send_message(session_id: str, message: ChatMessage):
    """Send a message to an existing conversation"""
    try:
        # Check if conversation exists
        if session_id not in conversations:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        # Get current conversation state
        current_state = conversations[session_id]
        
        # Process the message through the workflow
        result = await workflow.process_message(session_id, message.message, current_state)
        
        # Update stored conversation
        conversations[session_id] = result
        
        # Get the last assistant message
        assistant_messages = [
            msg for msg in result.conversation_history 
            if msg.get("role") == "assistant"
        ]
        last_message = assistant_messages[-1]["content"] if assistant_messages else "I understand. Please continue."
        
        # Generate suggested questions based on current phase
        suggested_questions = _get_suggested_questions(result.current_phase)
        
        return ChatResponse(
            session_id=session_id,
            message=last_message,
            current_phase=result.current_phase,
            suggested_questions=suggested_questions,
            phase_progress=result.phase_completion
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing message: {str(e)}")

@app.get("/conversations/{session_id}/status")
async def get_conversation_status(session_id: str):
    """Get the current status of a conversation"""
    try:
        if session_id not in conversations:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        state = conversations[session_id]
        
        return {
            "session_id": session_id,
            "current_phase": state.current_phase,
            "phase_progress": state.phase_completion,
            "requirements_count": len(state.requirements),
            "stakeholders_count": len(state.stakeholders),
            "created_at": state.created_at.isoformat(),
            "last_updated": state.last_updated.isoformat(),
            "project_context": state.project_context.model_dump() if state.project_context else None
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting status: {str(e)}")

@app.get("/conversations/{session_id}/requirements")
async def get_requirements(session_id: str, req_type: Optional[str] = None):
    """Get all requirements for a conversation, optionally filtered by type"""
    try:
        if session_id not in conversations:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        state = conversations[session_id]
        requirements = state.requirements
        
        # Filter by type if specified
        if req_type:
            requirements = [r for r in requirements if r.type == req_type]
        
        return {
            "session_id": session_id,
            "requirements": [r.model_dump() for r in requirements],
            "total_count": len(requirements)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting requirements: {str(e)}")

@app.get("/conversations/{session_id}/stakeholders")
async def get_stakeholders(session_id: str):
    """Get all stakeholders for a conversation"""
    try:
        if session_id not in conversations:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        state = conversations[session_id]
        
        return {
            "session_id": session_id,
            "stakeholders": [s.model_dump() for s in state.stakeholders],
            "total_count": len(state.stakeholders)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting stakeholders: {str(e)}")

@app.get("/conversations/{session_id}/history")
async def get_conversation_history(session_id: str, limit: Optional[int] = 50):
    """Get conversation history"""
    try:
        if session_id not in conversations:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        state = conversations[session_id]
        history = state.conversation_history
        
        # Limit results if specified
        if limit and limit > 0:
            history = history[-limit:]
        
        return {
            "session_id": session_id,
            "history": history,
            "total_messages": len(state.conversation_history)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting history: {str(e)}")

@app.get("/conversations")
async def list_conversations():
    """List all active conversations"""
    try:
        conversation_summaries = []
        for session_id, state in conversations.items():
            summary = {
                "session_id": session_id,
                "current_phase": state.current_phase,
                "requirements_count": len(state.requirements),
                "stakeholders_count": len(state.stakeholders),
                "created_at": state.created_at.isoformat(),
                "last_updated": state.last_updated.isoformat(),
                "project_name": state.project_context.project_name if state.project_context else None
            }
            conversation_summaries.append(summary)
        
        return {
            "conversations": conversation_summaries,
            "total_count": len(conversations)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing conversations: {str(e)}")

@app.delete("/conversations/{session_id}")
async def delete_conversation(session_id: str):
    """Delete a conversation"""
    try:
        if session_id not in conversations:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        del conversations[session_id]
        
        return {
            "message": f"Conversation {session_id} deleted successfully"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting conversation: {str(e)}")

@app.post("/conversations/{session_id}/export")
async def export_requirements(session_id: str, format: str = "json"):
    """Export requirements document in specified format"""
    try:
        if session_id not in conversations:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        state = conversations[session_id]
        
        if format.lower() == "json":
            # Export as JSON
            export_data = {
                "session_id": session_id,
                "project_context": state.project_context.model_dump(),
                "stakeholders": [s.model_dump() for s in state.stakeholders],
                "requirements": [r.model_dump() for r in state.requirements],
                "phase_completion": state.phase_completion,
                "exported_at": datetime.now().isoformat()
            }
            
            return JSONResponse(
                content=export_data,
                headers={
                    "Content-Disposition": f"attachment; filename=requirements_{session_id}.json"
                }
            )
        
        else:
            raise HTTPException(status_code=400, detail="Unsupported export format")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error exporting: {str(e)}")

def _get_suggested_questions(phase: str) -> List[str]:
    """Get suggested questions based on current phase"""
    suggestions = {
        "introduction": [
            "What type of project are you working on?",
            "What are your main business goals?",
            "Who are your target users?"
        ],
        "project_discovery": [
            "What problem does this project solve?",
            "What's the expected timeline?",
            "What's the budget range?",
            "What platforms should this support?"
        ],
        "stakeholder_identification": [
            "Who will be the primary users?",
            "Who will maintain this system?",
            "Who has decision-making authority?",
            "Are there any external partners involved?"
        ],
        "functional_requirements": [
            "What are the core features needed?",
            "How should users interact with the system?",
            "What data needs to be stored?",
            "What integrations are required?"
        ],
        "non_functional_requirements": [
            "How many users do you expect?",
            "What are your performance expectations?",
            "Are there security requirements?",
            "What about accessibility needs?"
        ],
        "constraints_assumptions": [
            "Are there any technical constraints?",
            "What's the budget limitation?",
            "Any compliance requirements?",
            "What assumptions should we validate?"
        ],
        "validation": [
            "Does this summary look correct?",
            "Are we missing anything important?",
            "Should we prioritize any requirements?",
            "Any corrections needed?"
        ]
    }
    
    return suggestions.get(phase, ["Please continue sharing your thoughts."])

if __name__ == "__main__":
    port = int(os.getenv("APP_PORT", 8000))
    host = os.getenv("APP_HOST", "127.0.0.1")
    debug = os.getenv("DEBUG", "True").lower() == "true"
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=debug,
        log_level="info"
    )
