from typing import List, Dict, Any
from datetime import datetime
import json
from models import ConversationState, Requirement, Stakeholder, ProjectContext

class RequirementsDocumentGenerator:
    """Generate structured requirements documents from conversation state"""
    
    def __init__(self):
        pass
    
    def generate_markdown_document(self, state: ConversationState) -> str:
        """Generate a comprehensive requirements document in Markdown format"""
        
        # Header
        doc = f"""# Requirements Specification

**Project:** {state.project_context.project_name or 'Untitled Project'}
**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Session ID:** {state.session_id}

---

## 1. Executive Summary

### Project Overview
"""
        
        # Project Context
        if state.project_context.project_type:
            doc += f"**Project Type:** {state.project_context.project_type.replace('_', ' ').title()}\n"
        
        if state.project_context.budget_range:
            doc += f"**Budget:** {state.project_context.budget_range}\n"
            
        if state.project_context.timeline:
            doc += f"**Timeline:** {state.project_context.timeline}\n"
        
        # Business Goals
        if state.project_context.business_goals:
            doc += "\n### Business Goals\n"
            for goal in state.project_context.business_goals:
                doc += f"- {goal}\n"
        
        # Target Users
        if state.project_context.target_users:
            doc += "\n### Target Users\n"
            for user in state.project_context.target_users:
                doc += f"- {user}\n"
        
        # Stakeholders Section
        if state.stakeholders:
            doc += "\n---\n\n## 2. Stakeholders\n\n"
            doc += "| Name | Role | Department | Influence | Interest |\n"
            doc += "|------|------|------------|-----------|----------|\n"
            
            for stakeholder in state.stakeholders:
                doc += f"| {stakeholder.name} | {stakeholder.role} | {stakeholder.department or 'N/A'} | {stakeholder.influence} | {stakeholder.interest} |\n"
        
        # Requirements Sections
        doc += "\n---\n\n## 3. Requirements\n\n"
        
        # Functional Requirements
        functional_reqs = [r for r in state.requirements if r.type == "functional"]
        if functional_reqs:
            doc += "### 3.1 Functional Requirements\n\n"
            
            # Group by category
            categories = {}
            for req in functional_reqs:
                if req.category not in categories:
                    categories[req.category] = []
                categories[req.category].append(req)
            
            for category, reqs in categories.items():
                doc += f"#### {category.replace('_', ' ').title()}\n\n"
                for req in reqs:
                    doc += f"**{req.id}** - {req.description}\n"
                    doc += f"- **Priority:** {req.priority.replace('_', ' ').title()}\n"
                    doc += f"- **Stakeholder:** {req.stakeholder}\n"
                    doc += f"- **Status:** {req.status.title()}\n"
                    if req.notes:
                        doc += f"- **Notes:** {req.notes}\n"
                    doc += "\n"
        
        # Non-Functional Requirements
        nf_reqs = [r for r in state.requirements if r.type == "non_functional"]
        if nf_reqs:
            doc += "### 3.2 Non-Functional Requirements\n\n"
            
            # Group by category
            categories = {}
            for req in nf_reqs:
                if req.category not in categories:
                    categories[req.category] = []
                categories[req.category].append(req)
            
            for category, reqs in categories.items():
                doc += f"#### {category.replace('_', ' ').title()}\n\n"
                for req in reqs:
                    doc += f"**{req.id}** - {req.description}\n"
                    doc += f"- **Priority:** {req.priority.replace('_', ' ').title()}\n"
                    doc += f"- **Stakeholder:** {req.stakeholder}\n"
                    doc += f"- **Status:** {req.status.title()}\n"
                    if req.notes:
                        doc += f"- **Notes:** {req.notes}\n"
                    doc += "\n"
        
        # Constraints
        constraints = [r for r in state.requirements if r.type == "constraint"]
        if constraints:
            doc += "### 3.3 Constraints\n\n"
            for req in constraints:
                doc += f"**{req.id}** - {req.description}\n"
                if req.notes:
                    doc += f"- **Notes:** {req.notes}\n"
                doc += "\n"
        
        # Assumptions
        assumptions = [r for r in state.requirements if r.type == "assumption"]
        if assumptions:
            doc += "### 3.4 Assumptions\n\n"
            for req in assumptions:
                doc += f"**{req.id}** - {req.description}\n"
                if req.notes:
                    doc += f"- **Notes:** {req.notes}\n"
                doc += "\n"
        
        # Requirements Summary
        doc += "\n---\n\n## 4. Requirements Summary\n\n"
        doc += f"- **Total Requirements:** {len(state.requirements)}\n"
        doc += f"- **Functional Requirements:** {len(functional_reqs)}\n"
        doc += f"- **Non-Functional Requirements:** {len(nf_reqs)}\n"
        doc += f"- **Constraints:** {len(constraints)}\n"
        doc += f"- **Assumptions:** {len(assumptions)}\n"
        
        # Priority Breakdown
        priority_counts = {}
        for req in state.requirements:
            priority = req.priority
            priority_counts[priority] = priority_counts.get(priority, 0) + 1
        
        if priority_counts:
            doc += "\n### Priority Breakdown\n"
            for priority, count in sorted(priority_counts.items()):
                doc += f"- **{priority.replace('_', ' ').title()}:** {count}\n"
        
        # Status Breakdown
        status_counts = {}
        for req in state.requirements:
            status = req.status
            status_counts[status] = status_counts.get(status, 0) + 1
        
        if status_counts:
            doc += "\n### Status Breakdown\n"
            for status, count in sorted(status_counts.items()):
                doc += f"- **{status.title()}:** {count}\n"
        
        # Appendix
        doc += "\n---\n\n## 5. Appendix\n\n"
        doc += "### Phase Completion Status\n"
        for phase, completed in state.phase_completion.items():
            status = "✅ Complete" if completed else "⏳ In Progress"
            doc += f"- **{phase.replace('_', ' ').title()}:** {status}\n"
        
        doc += f"\n### Document Information\n"
        doc += f"- **Created:** {state.created_at.strftime('%Y-%m-%d %H:%M:%S')}\n"
        doc += f"- **Last Updated:** {state.last_updated.strftime('%Y-%m-%d %H:%M:%S')}\n"
        doc += f"- **Total Messages:** {len(state.conversation_history)}\n"
        
        return doc
    
    def generate_json_export(self, state: ConversationState) -> Dict[str, Any]:
        """Generate a structured JSON export of all requirements data"""
        
        return {
            "metadata": {
                "session_id": state.session_id,
                "generated_at": datetime.now().isoformat(),
                "created_at": state.created_at.isoformat(),
                "last_updated": state.last_updated.isoformat(),
                "current_phase": state.current_phase,
                "total_messages": len(state.conversation_history)
            },
            "project_context": {
                "name": state.project_context.project_name,
                "type": state.project_context.project_type,
                "budget_range": state.project_context.budget_range,
                "timeline": state.project_context.timeline,
                "target_users": state.project_context.target_users,
                "business_goals": state.project_context.business_goals
            },
            "stakeholders": [
                {
                    "name": s.name,
                    "role": s.role,
                    "department": s.department,
                    "influence": s.influence,
                    "interest": s.interest,
                    "contact_info": s.contact_info
                }
                for s in state.stakeholders
            ],
            "requirements": {
                "functional": [
                    {
                        "id": r.id,
                        "category": r.category,
                        "description": r.description,
                        "priority": r.priority,
                        "stakeholder": r.stakeholder,
                        "status": r.status,
                        "notes": r.notes
                    }
                    for r in state.requirements if r.type == "functional"
                ],
                "non_functional": [
                    {
                        "id": r.id,
                        "category": r.category,
                        "description": r.description,
                        "priority": r.priority,
                        "stakeholder": r.stakeholder,
                        "status": r.status,
                        "notes": r.notes
                    }
                    for r in state.requirements if r.type == "non_functional"
                ],
                "constraints": [
                    {
                        "id": r.id,
                        "category": r.category,
                        "description": r.description,
                        "stakeholder": r.stakeholder,
                        "notes": r.notes
                    }
                    for r in state.requirements if r.type == "constraint"
                ],
                "assumptions": [
                    {
                        "id": r.id,
                        "category": r.category,
                        "description": r.description,
                        "stakeholder": r.stakeholder,
                        "notes": r.notes
                    }
                    for r in state.requirements if r.type == "assumption"
                ]
            },
            "summary": {
                "total_requirements": len(state.requirements),
                "functional_count": len([r for r in state.requirements if r.type == "functional"]),
                "non_functional_count": len([r for r in state.requirements if r.type == "non_functional"]),
                "constraints_count": len([r for r in state.requirements if r.type == "constraint"]),
                "assumptions_count": len([r for r in state.requirements if r.type == "assumption"]),
                "stakeholders_count": len(state.stakeholders),
                "phase_completion": state.phase_completion
            }
        }
    
    def generate_csv_requirements(self, state: ConversationState) -> str:
        """Generate a CSV export of requirements"""
        
        csv_content = "ID,Type,Category,Description,Priority,Stakeholder,Status,Notes\n"
        
        for req in state.requirements:
            # Escape quotes and commas in CSV
            description = req.description.replace('"', '""').replace('\n', ' ')
            notes = (req.notes or "").replace('"', '""').replace('\n', ' ')
            
            csv_content += f'"{req.id}","{req.type}","{req.category}","{description}","{req.priority}","{req.stakeholder}","{req.status}","{notes}"\n'
        
        return csv_content
    
    def generate_user_story_format(self, state: ConversationState) -> str:
        """Generate requirements in user story format"""
        
        doc = f"# User Stories - {state.project_context.project_name or 'Project'}\n\n"
        
        functional_reqs = [r for r in state.requirements if r.type == "functional"]
        
        if functional_reqs:
            doc += "## Epic: Core Functionality\n\n"
            
            for req in functional_reqs:
                # Convert requirement to user story format
                doc += f"### {req.id}\n"
                doc += f"**As a** {self._extract_user_role(req.stakeholder)},\n"
                doc += f"**I want** {req.description.lower()},\n"
                doc += f"**So that** I can achieve my goals.\n\n"
                
                doc += f"**Priority:** {req.priority.replace('_', ' ').title()}\n"
                doc += f"**Status:** {req.status.title()}\n"
                
                if req.notes:
                    doc += f"**Notes:** {req.notes}\n"
                
                doc += "\n**Acceptance Criteria:**\n"
                doc += "- [ ] Criteria to be defined\n"
                doc += "- [ ] Testing requirements to be specified\n\n"
                doc += "---\n\n"
        
        return doc
    
    def _extract_user_role(self, stakeholder: str) -> str:
        """Extract user role for user stories"""
        # Simple mapping - could be enhanced
        role_mapping = {
            "user": "user",
            "admin": "administrator", 
            "manager": "manager",
            "customer": "customer",
            "client": "client"
        }
        
        stakeholder_lower = stakeholder.lower()
        for key, value in role_mapping.items():
            if key in stakeholder_lower:
                return value
        
        return stakeholder