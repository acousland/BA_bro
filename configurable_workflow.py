"""
Configuration-driven workflow engine for LangGraph
Reads workflow definition from YAML config and builds the graph dynamically
"""
import yaml
import json
import os
from typing import Dict, List, Any, Callable, Union, Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, END, START
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, AIMessage, SystemMessage
from datetime import datetime
import operator
from dotenv import load_dotenv
import re

# Load environment variables
load_dotenv()

class ConfigurableWorkflowState(TypedDict):
    """Configurable workflow state"""
    messages: Annotated[List[Dict[str, str]], operator.add]
    current_phase: str
    session_id: str
    project_context: Dict[str, Any]
    stakeholders: List[Dict[str, Any]]
    requirements: List[Dict[str, Any]]
    phase_completion: Dict[str, bool]
    user_input: str

class ConfigurableWorkflowEngine:
    """Engine that builds workflows from configuration"""
    
    def __init__(self, config_path: str):
        self.config_path = config_path
        self.config = self._load_config()
        self.llm = self._initialize_llm()
        self.workflow = None
        
    def _load_config(self) -> Dict[str, Any]:
        """Load workflow configuration from YAML or JSON file"""
        try:
            with open(self.config_path, 'r') as f:
                if self.config_path.endswith('.yaml') or self.config_path.endswith('.yml'):
                    return yaml.safe_load(f)
                else:
                    return json.load(f)
        except Exception as e:
            raise Exception(f"Failed to load workflow config: {e}")
    
    def _initialize_llm(self):
        """Initialize the LLM"""
        try:
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                print("Warning: OPENAI_API_KEY not found")
                return None
            return ChatOpenAI(
                model="gpt-4o-mini",
                temperature=0.1,
                openai_api_key=api_key
            )
        except Exception as e:
            print(f"Warning: Could not initialize LLM: {e}")
            return None
    
    def build_workflow(self) -> StateGraph:
        """Build the workflow from configuration"""
        workflow = StateGraph(ConfigurableWorkflowState)
        
        # Add nodes from config
        for node_id, node_config in self.config["nodes"].items():
            node_function = self._create_node_function(node_id, node_config)
            workflow.add_node(node_id, node_function)
        
        # Add edges from config
        for node_id, node_config in self.config["nodes"].items():
            routing = node_config.get("routing", {})
            
            if routing.get("type") == "direct":
                # Simple direct edge
                target = routing["target"]
                if target == "end":
                    workflow.add_edge(node_id, END)
                else:
                    workflow.add_edge(node_id, target)
                    
            elif routing.get("type") == "conditional":
                # Conditional edge with routing function
                routing_func = self._create_routing_function(node_id, routing)
                targets = {}
                
                for condition in routing["conditions"]:
                    target = condition["target"]
                    if target == "end":
                        targets[target] = END
                    else:
                        targets[target] = target
                
                workflow.add_conditional_edges(
                    node_id,
                    routing_func,
                    targets
                )
            
            elif routing.get("type") == "end":
                # End node
                workflow.add_edge(node_id, END)
        
        # Set entry point
        entry_point = self.config["workflow_config"]["entry_point"]
        workflow.set_entry_point(entry_point)
        
        return workflow.compile()
    
    def _create_node_function(self, node_id: str, node_config: Dict[str, Any]) -> Callable:
        """Create a node function from configuration"""
        def node_function(state: ConfigurableWorkflowState) -> ConfigurableWorkflowState:
            # Apply state updates from config
            state_updates = node_config.get("state_updates", {})
            for key, value in state_updates.items():
                if "." in key:
                    # Nested key like "phase_completion.validation"
                    parts = key.split(".")
                    current = state
                    for part in parts[:-1]:
                        if part not in current:
                            current[part] = {}
                        current = current[part]
                    current[parts[-1]] = value
                else:
                    state[key] = value
            
            # Handle default message
            if "default_message" in node_config:
                state["messages"].append({
                    "role": "assistant",
                    "content": node_config["default_message"],
                    "timestamp": datetime.now().isoformat()
                })
                return state
            
            # Handle LLM-based response
            if self.llm and "system_prompt" in node_config:
                try:
                    system_prompt = node_config["system_prompt"]
                    
                    # Get last user message
                    user_messages = [msg for msg in state.get("messages", []) if msg.get("role") == "user"]
                    last_user_message = user_messages[-1]["content"] if user_messages else state.get("user_input", "Please continue.")
                    
                    messages = [
                        SystemMessage(content=system_prompt),
                        HumanMessage(content=last_user_message)
                    ]
                    
                    result = self.llm.invoke(messages)
                    response = result.content
                    
                    state["messages"].append({
                        "role": "assistant", 
                        "content": response,
                        "timestamp": datetime.now().isoformat()
                    })
                    
                    # Apply extraction rules
                    self._apply_extraction_rules(state, node_config.get("extraction_rules", []), last_user_message)
                    
                except Exception as e:
                    # Fallback message
                    fallback = f"I understand. Let's continue with {node_config['name'].lower()}."
                    state["messages"].append({
                        "role": "assistant",
                        "content": fallback, 
                        "timestamp": datetime.now().isoformat()
                    })
            
            return state
        
        return node_function
    
    def _create_routing_function(self, node_id: str, routing_config: Dict[str, Any]) -> Callable:
        """Create a routing function from configuration"""
        def routing_function(state: ConfigurableWorkflowState) -> str:
            conditions = routing_config["conditions"]
            
            for condition in conditions:
                condition_str = condition["condition"]
                
                # Handle different condition types
                if condition_str == "default":
                    return condition["target"]
                
                elif "message_count" in condition_str:
                    # Extract threshold from condition like "message_count > 4"
                    match = re.search(r"message_count\s*>\s*(\d+)", condition_str)
                    if match:
                        threshold = int(match.group(1))
                        message_count = len(state.get("messages", []))
                        if message_count > threshold:
                            return condition["target"]
                
                elif condition_str == "validation_confirmed":
                    # Check for confirmation keywords in last message
                    user_messages = [msg for msg in state.get("messages", []) if msg.get("role") == "user"]
                    if user_messages:
                        last_message = user_messages[-1]["content"].lower()
                        confirmation_keywords = ["yes", "correct", "looks good", "confirmed", "approve"]
                        if any(keyword in last_message for keyword in confirmation_keywords):
                            return condition["target"]
                
                elif condition_str == "needs_more_functional":
                    # Check if user wants to add more functional requirements
                    user_messages = [msg for msg in state.get("messages", []) if msg.get("role") == "user"]
                    if user_messages:
                        last_message = user_messages[-1]["content"].lower()
                        gap_keywords = ["missing", "need more", "forgot", "add", "functional"]
                        if any(keyword in last_message for keyword in gap_keywords):
                            return condition["target"]
            
            # Default fallback
            return routing_config["conditions"][-1]["target"]
        
        return routing_function
    
    def _apply_extraction_rules(self, state: ConfigurableWorkflowState, rules: List[Dict], user_input: str):
        """Apply extraction rules to update state based on user input"""
        for rule in rules:
            field = rule.get("field")
            patterns = rule.get("patterns", [])
            
            if field == "project_context.project_type":
                # Project type extraction
                user_input_lower = user_input.lower()
                for pattern in patterns:
                    if pattern in user_input_lower:
                        if "project_context" not in state:
                            state["project_context"] = {}
                        state["project_context"]["project_type"] = rule.get("value")
                        break
            
            elif rule.get("type") == "requirement_extraction":
                # Requirement extraction (simplified)
                req_type = rule.get("requirement_type")
                if any(pattern in user_input.lower() for pattern in patterns):
                    requirement = {
                        "id": f"REQ-{len(state['requirements'])+1:03d}",
                        "type": req_type,
                        "description": user_input,
                        "priority": "should_have",
                        "status": "draft",
                        "timestamp": datetime.now().isoformat()
                    }
                    state["requirements"].append(requirement)
    
    def get_workflow(self):
        """Get the compiled workflow"""
        if self.workflow is None:
            self.workflow = self.build_workflow()
        return self.workflow
    
    def get_config(self) -> Dict[str, Any]:
        """Get the loaded configuration"""
        return self.config
    
    def update_config(self, updates: Dict[str, Any]):
        """Update configuration dynamically"""
        self._deep_update(self.config, updates)
        # Rebuild workflow after config change
        self.workflow = None
    
    def _deep_update(self, base_dict: Dict, update_dict: Dict):
        """Deep update dictionary"""
        for key, value in update_dict.items():
            if isinstance(value, dict) and key in base_dict and isinstance(base_dict[key], dict):
                self._deep_update(base_dict[key], value)
            else:
                base_dict[key] = value

# Factory function to create workflow from config
def create_configurable_workflow(config_path: str = "workflow_config.yaml"):
    """Create a workflow from configuration file"""
    engine = ConfigurableWorkflowEngine(config_path)
    return engine.get_workflow()

# For LangGraph Studio compatibility
workflow = create_configurable_workflow("/Users/acousland/Documents/Code/BA_bro/workflow_config.yaml")

# Example usage and testing
if __name__ == "__main__":
    engine = ConfigurableWorkflowEngine("workflow_config.yaml")
    
    print("🔧 Configuration loaded:")
    print(f"   Workflow: {engine.config['workflow_config']['name']}")
    print(f"   Nodes: {len(engine.config['nodes'])}")
    print(f"   Entry point: {engine.config['workflow_config']['entry_point']}")
    
    # Build and test workflow
    workflow = engine.get_workflow()
    print("✅ Workflow built successfully!")
    
    # Print node sequence
    print(f"📋 Phase sequence: {' → '.join(engine.config['phase_sequence'])}")