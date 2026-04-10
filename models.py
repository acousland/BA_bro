from typing import List, Dict, Any, Optional, Literal
from pydantic import BaseModel, Field
from datetime import datetime

class Requirement(BaseModel):
    """Represents a single requirement"""
    id: str
    type: Literal["functional", "non_functional", "constraint", "assumption"]
    category: str  # e.g., "user_interface", "performance", "security"
    description: str
    priority: Literal["must_have", "should_have", "could_have", "wont_have"]
    stakeholder: str
    status: Literal["draft", "clarified", "validated", "approved"]
    notes: Optional[str] = None

class Stakeholder(BaseModel):
    """Represents a project stakeholder"""
    name: str
    role: str
    department: Optional[str] = None
    influence: Literal["high", "medium", "low"]
    interest: Literal["high", "medium", "low"]
    contact_info: Optional[str] = None

class ProjectContext(BaseModel):
    """Represents project context information"""
    project_name: Optional[str] = None
    project_type: Optional[str] = None  # e.g., "web_application", "mobile_app", "api"
    budget_range: Optional[str] = None
    timeline: Optional[str] = None
    target_users: List[str] = Field(default_factory=list)
    business_goals: List[str] = Field(default_factory=list)

class ConversationState(BaseModel):
    """Complete state of a requirements elicitation conversation"""
    session_id: str
    current_phase: Literal[
        "introduction", 
        "project_discovery", 
        "stakeholder_identification",
        "functional_requirements",
        "non_functional_requirements", 
        "constraints_assumptions",
        "validation",
        "documentation",
        "completed"
    ] = "introduction"
    
    # Collected information
    project_context: ProjectContext = Field(default_factory=ProjectContext)
    stakeholders: List[Stakeholder] = Field(default_factory=list)
    requirements: List[Requirement] = Field(default_factory=list)
    
    # Conversation tracking
    conversation_history: List[Dict[str, str]] = Field(default_factory=list)
    current_questions: List[str] = Field(default_factory=list)
    pending_clarifications: List[str] = Field(default_factory=list)
    
    # Progress tracking
    phase_completion: Dict[str, bool] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.now)
    last_updated: datetime = Field(default_factory=datetime.now)
    
    def add_message(self, role: str, content: str):
        """Add a message to the conversation history"""
        self.conversation_history.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
        self.last_updated = datetime.now()
    
    def add_requirement(self, requirement: Requirement):
        """Add a new requirement"""
        self.requirements.append(requirement)
        self.last_updated = datetime.now()
    
    def mark_phase_complete(self, phase: str):
        """Mark a phase as completed"""
        self.phase_completion[phase] = True
        self.last_updated = datetime.now()

class ChatMessage(BaseModel):
    """API request/response message"""
    session_id: str
    message: str
    role: Literal["user", "assistant"] = "user"

class ChatResponse(BaseModel):
    """API response for chat messages"""
    session_id: str
    message: str
    current_phase: str
    suggested_questions: List[str] = Field(default_factory=list)
    phase_progress: Dict[str, bool] = Field(default_factory=dict)