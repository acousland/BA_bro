import os
from typing import Dict, List, Any, Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, END, START
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, AIMessage, SystemMessage
from datetime import datetime
import operator
from dotenv import load_dotenv

# Load environment variables at module level
load_dotenv()

# Simplified state for LangGraph Studio
class WorkflowState(TypedDict):
    """State for LangGraph Studio workflow"""
    messages: Annotated[List[Dict[str, str]], operator.add]
    current_phase: str
    session_id: str
    project_context: Dict[str, Any]
    stakeholders: List[Dict[str, Any]]
    requirements: List[Dict[str, Any]]
    phase_completion: Dict[str, bool]
    user_input: str
    
def initialize_llm():
    """Initialize the LLM with proper error handling"""
    try:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            print("Warning: OPENAI_API_KEY not found in environment")
            return None
            
        print(f"✅ Found OpenAI API Key: {api_key[:10]}...")
        return ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0.1,
            openai_api_key=api_key
        )
    except Exception as e:
        print(f"Warning: Could not initialize OpenAI client: {e}")
        return None

# Initialize LLM globally
llm = initialize_llm()

def introduction_node(state: WorkflowState) -> WorkflowState:
    """Introduction and welcome node"""
    if not state.get("messages"):
        intro_message = """
        Welcome to the Requirements Elicitation Assistant! I'm here to help you systematically gather and organize requirements for your project.
        
        We'll work through several phases together:
        1. **Project Discovery** - Understanding your project goals and context
        2. **Stakeholder Identification** - Identifying who's involved and affected
        3. **Functional Requirements** - What the system should do
        4. **Non-Functional Requirements** - How well the system should perform
        5. **Constraints & Assumptions** - Limitations and assumptions
        6. **Validation** - Reviewing and confirming our findings
        7. **Documentation** - Generating structured requirements
        
        Let's start! Can you tell me briefly about your project? What are you trying to build or achieve?
        """
        
        state["messages"].append({
            "role": "assistant",
            "content": intro_message.strip(),
            "timestamp": datetime.now().isoformat()
        })
        state["current_phase"] = "project_discovery"
    
    return state

def project_discovery_node(state: WorkflowState) -> WorkflowState:
    """Discover basic project information"""
    if not llm:
        state["messages"].append({
            "role": "assistant", 
            "content": "I'm ready to help with project discovery. Please tell me about your project goals, timeline, and target users.",
            "timestamp": datetime.now().isoformat()
        })
        return state
    
    system_prompt = """
    You are a skilled business analyst conducting project discovery. Your goal is to understand:
    - Project name and type (web app, mobile app, API, etc.)
    - Primary business goals and objectives
    - Target users/customers
    - High-level scope and vision
    - Budget and timeline constraints if mentioned
    
    Ask focused questions to gather this information. Be conversational but professional.
    If you have enough basic project information, suggest moving to stakeholder identification.
    """
    
    # Get the last user message
    user_messages = [msg for msg in state.get("messages", []) if msg.get("role") == "user"]
    last_user_message = user_messages[-1]["content"] if user_messages else state.get("user_input", "Please continue.")
    
    try:
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=last_user_message)
        ]
        
        result = llm.invoke(messages)
        response = result.content
        
        state["messages"].append({
            "role": "assistant",
            "content": response,
            "timestamp": datetime.now().isoformat()
        })
        
        # Simple project context extraction
        if any(keyword in last_user_message.lower() for keyword in ["web", "website", "online"]):
            state["project_context"]["project_type"] = "web_application"
        elif any(keyword in last_user_message.lower() for keyword in ["mobile", "app", "android", "ios"]):
            state["project_context"]["project_type"] = "mobile_app"
        elif any(keyword in last_user_message.lower() for keyword in ["api", "service", "backend"]):
            state["project_context"]["project_type"] = "api"
        
    except Exception as e:
        state["messages"].append({
            "role": "assistant",
            "content": f"I understand you're working on a project. Can you tell me more about what you're trying to build? (Note: {str(e)})",
            "timestamp": datetime.now().isoformat()
        })
    
    return state

def stakeholder_identification_node(state: WorkflowState) -> WorkflowState:
    """Identify project stakeholders"""
    if not llm:
        state["messages"].append({
            "role": "assistant",
            "content": "Let's identify your project stakeholders. Who will be using, managing, or affected by this system?",
            "timestamp": datetime.now().isoformat()
        })
        return state
    
    system_prompt = """
    You are identifying project stakeholders. Focus on understanding:
    - Who will use the system (end users, customers)
    - Who will manage/maintain it (administrators, IT staff)
    - Who has decision-making authority (sponsors, managers)
    - Who will be impacted by the system (other departments, partners)
    
    For each stakeholder, try to understand their role, influence level, and primary interests.
    Ask specific questions to identify all relevant stakeholders.
    """
    
    user_messages = [msg for msg in state.get("messages", []) if msg.get("role") == "user"]
    last_user_message = user_messages[-1]["content"] if user_messages else state.get("user_input", "Please continue.")
    
    try:
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=last_user_message)
        ]
        
        result = llm.invoke(messages)
        response = result.content
        
        state["messages"].append({
            "role": "assistant",
            "content": response,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        state["messages"].append({
            "role": "assistant",
            "content": "Who are the key people involved in or affected by this project? Let's identify all the stakeholders.",
            "timestamp": datetime.now().isoformat()
        })
    
    return state

def functional_requirements_node(state: WorkflowState) -> WorkflowState:
    """Gather functional requirements"""
    if not llm:
        state["messages"].append({
            "role": "assistant",
            "content": "Now let's gather functional requirements - what should the system actually DO? What features and capabilities do you need?",
            "timestamp": datetime.now().isoformat()
        })
        return state
    
    system_prompt = """
    You are gathering functional requirements - what the system should DO. Focus on:
    - Core features and capabilities
    - User workflows and use cases
    - Data input/output requirements
    - Integration requirements
    - Business rules and logic
    
    Ask specific questions about user actions, system responses, and business processes.
    Try to identify concrete, testable functional requirements.
    """
    
    user_messages = [msg for msg in state.get("messages", []) if msg.get("role") == "user"]
    last_user_message = user_messages[-1]["content"] if user_messages else state.get("user_input", "Please continue.")
    
    try:
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=last_user_message)
        ]
        
        result = llm.invoke(messages)
        response = result.content
        
        state["messages"].append({
            "role": "assistant",
            "content": response,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        state["messages"].append({
            "role": "assistant",
            "content": "What are the main features and functions your system needs to have? What should users be able to do?",
            "timestamp": datetime.now().isoformat()
        })
    
    return state

def non_functional_requirements_node(state: WorkflowState) -> WorkflowState:
    """Gather non-functional requirements"""
    system_prompt = """
    You are gathering non-functional requirements - HOW WELL the system should perform. Focus on:
    - Performance requirements (speed, response time)
    - Scalability needs (concurrent users, data volume)
    - Security requirements (authentication, authorization, data protection)
    - Usability requirements (accessibility, user experience)
    - Reliability and availability needs
    - Compliance and regulatory requirements
    """
    
    state["messages"].append({
        "role": "assistant",
        "content": "Now let's discuss non-functional requirements - how well should your system perform? What are your expectations for performance, security, scalability, and usability?",
        "timestamp": datetime.now().isoformat()
    })
    
    return state

def validation_node(state: WorkflowState) -> WorkflowState:
    """Validate and review collected requirements"""
    summary = f"""
    Let me summarize what we've discussed:
    
    **Project Type**: {state.get('project_context', {}).get('project_type', 'Not specified')}
    **Stakeholders Identified**: {len(state.get('stakeholders', []))}
    **Requirements Gathered**: {len(state.get('requirements', []))}
    **Messages Exchanged**: {len(state.get('messages', []))}
    
    Based on our conversation, I can see we've covered the key areas. 
    Would you like to review any specific area in more detail, or shall we move to documentation?
    """
    
    state["messages"].append({
        "role": "assistant",
        "content": summary.strip(),
        "timestamp": datetime.now().isoformat()
    })
    
    return state

def documentation_node(state: WorkflowState) -> WorkflowState:
    """Generate final requirements documentation"""
    doc_message = """
    Perfect! Based on our conversation, I can help you generate a comprehensive requirements document.
    
    The document will include:
    - Project overview and context
    - Stakeholder analysis
    - Functional requirements
    - Non-functional requirements
    - Constraints and assumptions
    
    Your requirements elicitation session is now complete! You can export the full conversation and 
    requirements data using the API endpoints.
    """
    
    state["messages"].append({
        "role": "assistant",
        "content": doc_message.strip(),
        "timestamp": datetime.now().isoformat()
    })
    
    state["current_phase"] = "completed"
    state["phase_completion"]["documentation"] = True
    
    return state

# Routing functions
def route_from_introduction(state: WorkflowState) -> str:
    """Route from introduction to project discovery"""
    return "project_discovery"

def route_from_project_discovery(state: WorkflowState) -> str:
    """Route from project discovery based on conversation length"""
    message_count = len(state.get("messages", []))
    if message_count > 4:  # After a few exchanges, move on
        return "stakeholder_identification"
    return "project_discovery"

def route_from_stakeholders(state: WorkflowState) -> str:
    """Route from stakeholder identification"""
    message_count = len(state.get("messages", []))
    if message_count > 8:  # After discussing stakeholders
        return "functional_requirements"
    return "stakeholder_identification"

def route_from_functional(state: WorkflowState) -> str:
    """Route from functional requirements"""
    message_count = len(state.get("messages", []))
    if message_count > 12:  # After discussing functional requirements
        return "non_functional_requirements"
    return "functional_requirements"

def route_from_non_functional(state: WorkflowState) -> str:
    """Route from non-functional requirements"""
    return "validation"

def route_from_validation(state: WorkflowState) -> str:
    """Route from validation to documentation"""
    return "documentation"

# Build the workflow
def create_workflow():
    """Create the LangGraph workflow for LangGraph Studio"""
    
    workflow = StateGraph(WorkflowState)
    
    # Add nodes
    workflow.add_node("introduction", introduction_node)
    workflow.add_node("project_discovery", project_discovery_node)
    workflow.add_node("stakeholder_identification", stakeholder_identification_node)
    workflow.add_node("functional_requirements", functional_requirements_node)
    workflow.add_node("non_functional_requirements", non_functional_requirements_node)
    workflow.add_node("validation", validation_node)
    workflow.add_node("documentation", documentation_node)
    
    # Add edges
    workflow.add_conditional_edges(
        "introduction",
        route_from_introduction,
        {
            "project_discovery": "project_discovery"
        }
    )
    
    workflow.add_conditional_edges(
        "project_discovery",
        route_from_project_discovery,
        {
            "stakeholder_identification": "stakeholder_identification",
            "project_discovery": "project_discovery"
        }
    )
    
    workflow.add_conditional_edges(
        "stakeholder_identification",
        route_from_stakeholders,
        {
            "functional_requirements": "functional_requirements",
            "stakeholder_identification": "stakeholder_identification"
        }
    )
    
    workflow.add_conditional_edges(
        "functional_requirements",
        route_from_functional,
        {
            "non_functional_requirements": "non_functional_requirements",
            "functional_requirements": "functional_requirements"
        }
    )
    
    workflow.add_conditional_edges(
        "non_functional_requirements",
        route_from_non_functional,
        {
            "validation": "validation"
        }
    )
    
    workflow.add_conditional_edges(
        "validation",
        route_from_validation,
        {
            "documentation": "documentation"
        }
    )
    
    workflow.add_edge("documentation", END)
    
    # Set entry point
    workflow.set_entry_point("introduction")
    
    return workflow

# Create the workflow instance
workflow = create_workflow().compile()

# For LangGraph Studio compatibility
class RequirementsElicitationWorkflow:
    """Wrapper class for backward compatibility"""
    def __init__(self):
        self.workflow = workflow