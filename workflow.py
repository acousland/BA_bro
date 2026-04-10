import os
from typing import Dict, List, Any
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, AIMessage, SystemMessage
from models import ConversationState, Requirement, Stakeholder, ProjectContext
import uuid
import re
from datetime import datetime

class RequirementsElicitationWorkflow:
    """LangGraph workflow for guided requirements elicitation"""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0.1,
            openai_api_key=os.getenv("OPENAI_API_KEY")
        )
        self.workflow = self._build_workflow()
    
    def _build_workflow(self) -> StateGraph:
        """Build the LangGraph workflow"""
        workflow = StateGraph(ConversationState)
        
        # Add nodes for each phase
        workflow.add_node("introduction", self.introduction_node)
        workflow.add_node("project_discovery", self.project_discovery_node)
        workflow.add_node("stakeholder_identification", self.stakeholder_identification_node)
        workflow.add_node("functional_requirements", self.functional_requirements_node)
        workflow.add_node("non_functional_requirements", self.non_functional_requirements_node)
        workflow.add_node("constraints_assumptions", self.constraints_assumptions_node)
        workflow.add_node("validation", self.validation_node)
        workflow.add_node("documentation", self.documentation_node)
        
        # Add conditional edges based on current phase
        workflow.add_conditional_edges(
            "introduction",
            self._route_from_introduction,
            {
                "project_discovery": "project_discovery",
                "end": END
            }
        )
        
        workflow.add_conditional_edges(
            "project_discovery", 
            self._route_from_project_discovery,
            {
                "stakeholder_identification": "stakeholder_identification",
                "functional_requirements": "functional_requirements",
                "continue": "project_discovery"
            }
        )
        
        workflow.add_conditional_edges(
            "stakeholder_identification",
            self._route_from_stakeholders,
            {
                "functional_requirements": "functional_requirements",
                "continue": "stakeholder_identification"
            }
        )
        
        workflow.add_conditional_edges(
            "functional_requirements",
            self._route_from_functional,
            {
                "non_functional_requirements": "non_functional_requirements",
                "continue": "functional_requirements"
            }
        )
        
        workflow.add_conditional_edges(
            "non_functional_requirements",
            self._route_from_non_functional,
            {
                "constraints_assumptions": "constraints_assumptions",
                "continue": "non_functional_requirements"
            }
        )
        
        workflow.add_conditional_edges(
            "constraints_assumptions",
            self._route_from_constraints,
            {
                "validation": "validation",
                "continue": "constraints_assumptions"
            }
        )
        
        workflow.add_conditional_edges(
            "validation",
            self._route_from_validation,
            {
                "documentation": "documentation",
                "functional_requirements": "functional_requirements",
                "continue": "validation"
            }
        )
        
        workflow.add_edge("documentation", END)
        
        # Set entry point
        workflow.set_entry_point("introduction")
        
        return workflow.compile()
    
    async def introduction_node(self, state: ConversationState) -> ConversationState:
        """Introduction and welcome node"""
        if not state.conversation_history:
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
            
            state.add_message("assistant", intro_message.strip())
            state.current_phase = "project_discovery"
        
        return state
    
    async def project_discovery_node(self, state: ConversationState) -> ConversationState:
        """Discover basic project information"""
        context = self._build_conversation_context(state)
        
        system_prompt = """
        You are a skilled business analyst conducting project discovery. Your goal is to understand:
        - Project name and type (web app, mobile app, API, etc.)
        - Primary business goals and objectives
        - Target users/customers
        - High-level scope and vision
        - Budget and timeline constraints if mentioned
        
        Ask focused questions to gather this information. Be conversational but professional.
        If you have enough basic project information, suggest moving to stakeholder identification.
        
        Current project context: {context}
        """.format(context=context)
        
        response = await self._get_llm_response(state, system_prompt)
        state.add_message("assistant", response)
        
        # Extract and update project context
        self._extract_project_info(state, response)
        
        return state
    
    async def stakeholder_identification_node(self, state: ConversationState) -> ConversationState:
        """Identify project stakeholders"""
        context = self._build_conversation_context(state)
        
        system_prompt = """
        You are identifying project stakeholders. Focus on understanding:
        - Who will use the system (end users, customers)
        - Who will manage/maintain it (administrators, IT staff)
        - Who has decision-making authority (sponsors, managers)
        - Who will be impacted by the system (other departments, partners)
        
        For each stakeholder, try to understand their role, influence level, and primary interests.
        
        Current context: {context}
        Known stakeholders: {stakeholders}
        """.format(
            context=context,
            stakeholders=[s.model_dump() for s in state.stakeholders]
        )
        
        response = await self._get_llm_response(state, system_prompt)
        state.add_message("assistant", response)
        
        # Extract stakeholder information
        self._extract_stakeholder_info(state, response)
        
        return state
    
    async def functional_requirements_node(self, state: ConversationState) -> ConversationState:
        """Gather functional requirements"""
        context = self._build_conversation_context(state)
        
        system_prompt = """
        You are gathering functional requirements - what the system should DO. Focus on:
        - Core features and capabilities
        - User workflows and use cases
        - Data input/output requirements
        - Integration requirements
        - Business rules and logic
        
        Ask specific questions about user actions, system responses, and business processes.
        
        Current context: {context}
        Existing functional requirements: {requirements}
        """.format(
            context=context,
            requirements=[r.model_dump() for r in state.requirements if r.type == "functional"]
        )
        
        response = await self._get_llm_response(state, system_prompt)
        state.add_message("assistant", response)
        
        # Extract functional requirements
        self._extract_requirements(state, response, "functional")
        
        return state
    
    async def non_functional_requirements_node(self, state: ConversationState) -> ConversationState:
        """Gather non-functional requirements"""
        context = self._build_conversation_context(state)
        
        system_prompt = """
        You are gathering non-functional requirements - HOW WELL the system should perform. Focus on:
        - Performance requirements (speed, response time)
        - Scalability needs (concurrent users, data volume)
        - Security requirements (authentication, authorization, data protection)
        - Usability requirements (accessibility, user experience)
        - Reliability and availability needs
        - Compliance and regulatory requirements
        
        Current context: {context}
        Existing non-functional requirements: {requirements}
        """.format(
            context=context,
            requirements=[r.model_dump() for r in state.requirements if r.type == "non_functional"]
        )
        
        response = await self._get_llm_response(state, system_prompt)
        state.add_message("assistant", response)
        
        # Extract non-functional requirements
        self._extract_requirements(state, response, "non_functional")
        
        return state
    
    async def constraints_assumptions_node(self, state: ConversationState) -> ConversationState:
        """Gather constraints and assumptions"""
        context = self._build_conversation_context(state)
        
        system_prompt = """
        You are identifying constraints and assumptions:
        
        CONSTRAINTS (limitations that must be worked within):
        - Technical constraints (existing systems, platforms, technologies)
        - Business constraints (budget, timeline, resources)
        - Regulatory constraints (compliance, legal requirements)
        - Organizational constraints (policies, procedures)
        
        ASSUMPTIONS (things we believe to be true but should validate):
        - User behavior assumptions
        - Technical assumptions
        - Business assumptions
        - External dependencies
        
        Current context: {context}
        Existing constraints/assumptions: {constraints}
        """.format(
            context=context,
            constraints=[r.model_dump() for r in state.requirements if r.type in ["constraint", "assumption"]]
        )
        
        response = await self._get_llm_response(state, system_prompt)
        state.add_message("assistant", response)
        
        # Extract constraints and assumptions
        self._extract_requirements(state, response, "constraint")
        
        return state
    
    async def validation_node(self, state: ConversationState) -> ConversationState:
        """Validate and review collected requirements"""
        system_prompt = """
        You are reviewing and validating the collected requirements. Present a summary of:
        
        1. Project Overview
        2. Stakeholders identified
        3. Functional Requirements (grouped by category)
        4. Non-Functional Requirements
        5. Constraints and Assumptions
        
        Ask the user to review and confirm, or identify any gaps or corrections needed.
        
        Project: {project}
        Stakeholders: {stakeholders}
        Requirements: {requirements}
        """.format(
            project=state.project_context.model_dump(),
            stakeholders=[s.model_dump() for s in state.stakeholders],
            requirements=[r.model_dump() for r in state.requirements]
        )
        
        response = await self._get_llm_response(state, system_prompt)
        state.add_message("assistant", response)
        
        return state
    
    async def documentation_node(self, state: ConversationState) -> ConversationState:
        """Generate final requirements documentation"""
        system_prompt = """
        Generate a comprehensive requirements document summary. The user can then export this in various formats.
        Structure it as a professional requirements specification.
        """
        
        response = await self._get_llm_response(state, system_prompt)
        state.add_message("assistant", response)
        state.current_phase = "completed"
        state.mark_phase_complete("documentation")
        
        return state
    
    def _build_conversation_context(self, state: ConversationState) -> str:
        """Build context string from conversation history"""
        recent_messages = state.conversation_history[-6:]  # Last 6 messages
        context = ""
        for msg in recent_messages:
            role = msg.get("role", "unknown")
            content = msg.get("content", "")
            context += f"{role.title()}: {content}\n\n"
        return context.strip()
    
    async def _get_llm_response(self, state: ConversationState, system_prompt: str) -> str:
        """Get response from LLM"""
        # Get the last user message
        user_messages = [msg for msg in state.conversation_history if msg.get("role") == "user"]
        last_user_message = user_messages[-1]["content"] if user_messages else "Please continue."
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=last_user_message)
        ]
        
        result = await self.llm.ainvoke(messages)
        return result.content
    
    def _extract_project_info(self, state: ConversationState, response: str):
        """Extract project information from conversation"""
        # This is a simplified extraction - in practice, you might use more sophisticated NLP
        response_lower = response.lower()
        
        # Extract project type
        if "web app" in response_lower or "website" in response_lower:
            state.project_context.project_type = "web_application"
        elif "mobile app" in response_lower or "mobile" in response_lower:
            state.project_context.project_type = "mobile_app"
        elif "api" in response_lower:
            state.project_context.project_type = "api"
    
    def _extract_stakeholder_info(self, state: ConversationState, response: str):
        """Extract stakeholder information from conversation"""
        # Simplified extraction - could be enhanced with NLP
        pass
    
    def _extract_requirements(self, state: ConversationState, response: str, req_type: str):
        """Extract requirements from conversation"""
        # Simplified extraction - could be enhanced with NLP
        pass
    
    # Routing functions
    def _route_from_introduction(self, state: ConversationState) -> str:
        return "project_discovery"
    
    def _route_from_project_discovery(self, state: ConversationState) -> str:
        # Check if we have basic project info
        if state.project_context.project_name or len(state.conversation_history) > 4:
            return "stakeholder_identification"
        return "continue"
    
    def _route_from_stakeholders(self, state: ConversationState) -> str:
        # Check if we have enough stakeholders
        if len(state.stakeholders) > 1 or len(state.conversation_history) > 8:
            return "functional_requirements"
        return "continue"
    
    def _route_from_functional(self, state: ConversationState) -> str:
        # Check if we have functional requirements
        functional_reqs = [r for r in state.requirements if r.type == "functional"]
        if len(functional_reqs) > 3 or len(state.conversation_history) > 12:
            return "non_functional_requirements"
        return "continue"
    
    def _route_from_non_functional(self, state: ConversationState) -> str:
        # Check if we have non-functional requirements
        nf_reqs = [r for r in state.requirements if r.type == "non_functional"]
        if len(nf_reqs) > 2 or len(state.conversation_history) > 16:
            return "constraints_assumptions"
        return "continue"
    
    def _route_from_constraints(self, state: ConversationState) -> str:
        return "validation"
    
    def _route_from_validation(self, state: ConversationState) -> str:
        # Check if user confirmed or if we should continue gathering
        return "documentation"
    
    async def process_message(self, session_id: str, message: str, state: ConversationState) -> ConversationState:
        """Process a user message through the workflow"""
        # Add user message to history
        state.add_message("user", message)
        
        # Run the workflow
        result = await self.workflow.ainvoke(state)
        return result