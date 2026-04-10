"""
Example state initialization for LangGraph Studio
"""

def create_initial_state():
    """Create an initial state for the requirements elicitation workflow"""
    return {
        "messages": [],
        "current_phase": "introduction",
        "session_id": "studio-session",
        "project_context": {},
        "stakeholders": [],
        "requirements": [],
        "phase_completion": {},
        "user_input": ""
    }

# For testing in LangGraph Studio
initial_state = create_initial_state()

# Example with some user input
example_state = {
    "messages": [
        {
            "role": "user", 
            "content": "I want to build an e-commerce website for my jewelry business",
            "timestamp": "2025-09-28T10:00:00"
        }
    ],
    "current_phase": "project_discovery",
    "session_id": "example-session",
    "project_context": {
        "project_type": "web_application"
    },
    "stakeholders": [],
    "requirements": [],
    "phase_completion": {},
    "user_input": "I want to build an e-commerce website for my jewelry business"
}