# Configuration-Driven Workflow System

## 🎯 **Yes, you can move all nodes, edges, and logic to configuration files!**

I've created a complete configuration-driven system that separates workflow logic from implementation code.

## 📁 **Key Files Created:**

### **1. `workflow_config.json`** - The Master Configuration
Contains all workflow logic:
- **Nodes**: Each conversation phase with prompts and routing
- **Edges**: How nodes connect and transition logic  
- **Routing Functions**: Conditional logic for phase transitions
- **Extraction Rules**: How to parse user input and update state
- **Phase Sequence**: The overall conversation flow

### **2. `configurable_workflow.py`** - Configuration Engine
Reads the JSON config and dynamically builds the LangGraph workflow:
- Builds nodes from configuration
- Creates routing functions from config rules
- Handles state management and LLM calls
- Applies extraction rules automatically

### **3. `config_manager.py`** - Configuration Management Tools
Provides CLI tools to manage the configuration:
- Validate configuration integrity
- Add/update/remove nodes
- Backup configurations
- List and inspect nodes

## 🔧 **How It Works:**

### **Configuration Structure:**
```json
{
  "nodes": {
    "introduction": {
      "name": "Introduction",
      "system_prompt": "You are welcoming users...",
      "routing": {
        "type": "direct",
        "target": "project_discovery"
      }
    },
    "project_discovery": {
      "name": "Project Discovery", 
      "system_prompt": "You are gathering project info...",
      "routing": {
        "type": "conditional",
        "conditions": [
          {
            "condition": "message_count > 4",
            "target": "stakeholder_identification"
          }
        ]
      }
    }
  }
}
```

### **Dynamic Workflow Building:**
```python
# Engine reads config and builds workflow
engine = ConfigurableWorkflowEngine('workflow_config.json')
workflow = engine.get_workflow()  # Creates LangGraph workflow
```

## ✨ **Configuration Benefits:**

### **1. No Code Changes for Workflow Modifications**
```bash
# Change prompts, routing logic, or add nodes
vim workflow_config.json  

# Workflow automatically rebuilds
langgraph dev
```

### **2. Version Control for Business Logic**
```bash
git diff workflow_config.json  # See exactly what changed
git branch new-flow           # Create workflow variants
```

### **3. Non-Technical Team Configuration**
- Product managers can modify conversation flows
- Business analysts can update prompts
- No Python coding required

### **4. A/B Testing Different Flows**
```bash
# Switch between different configurations
cp workflow_config_v1.json workflow_config.json
cp workflow_config_v2.json workflow_config.json
```

## 🎛️ **Configuration Management:**

### **Validate Configuration:**
```bash
python config_manager.py validate
```

### **List All Nodes:**
```bash
python config_manager.py list
# Output: introduction, project_discovery, stakeholder_identification...
```

### **Get Node Information:**
```bash
python config_manager.py info project_discovery
# Shows: Name, Description, Function, Routing type
```

### **Backup Configuration:**
```bash
python config_manager.py backup
# Creates: workflow_config.json.backup_20250928_081500
```

## 📝 **Easy Configuration Changes:**

### **Example 1: Change Routing Logic**
```json
{
  "project_discovery": {
    "routing": {
      "conditions": [
        {
          "condition": "message_count > 6",  // Changed from 4 to 6
          "target": "stakeholder_identification"
        }
      ]
    }
  }
}
```

### **Example 2: Add New Node**
```json
{
  "nodes": {
    "risk_assessment": {
      "name": "Risk Assessment",
      "description": "Identify project risks and mitigation strategies",
      "system_prompt": "You are identifying project risks...",
      "routing": {
        "type": "direct",
        "target": "validation"
      }
    }
  }
}
```

### **Example 3: Modify System Prompts**
```json
{
  "functional_requirements": {
    "system_prompt": "You are a senior business analyst gathering functional requirements. Focus on:\n- Core system capabilities\n- User journeys and workflows\n- Data requirements\n- Integration needs\n\nAsk probing questions to uncover detailed requirements."
  }
}
```

## 🔄 **Routing Logic Types:**

### **1. Direct Routing**
```json
"routing": {
  "type": "direct",
  "target": "next_node"
}
```

### **2. Message Count Based**
```json
"routing": {
  "type": "conditional",
  "conditions": [
    {
      "condition": "message_count > 8",
      "target": "next_phase"
    },
    {
      "condition": "default",
      "target": "current_phase"
    }
  ]
}
```

### **3. Content-Based Routing**
```json
"routing": {
  "conditions": [
    {
      "condition": "validation_confirmed",  
      "target": "documentation"
    },
    {
      "condition": "needs_more_functional",
      "target": "functional_requirements"
    }
  ]
}
```

## 🎯 **Current Configuration Capabilities:**

✅ **Node Definition**: Name, description, prompts
✅ **Routing Logic**: Direct, conditional, message-based
✅ **State Management**: Automatic state updates
✅ **Content Extraction**: Project type, requirements, stakeholders
✅ **Validation**: Schema validation, integrity checks  
✅ **Management Tools**: CLI for config management

## 🚀 **Advanced Configuration (Future Extensions):**

### **Conditional Prompts:**
```json
"system_prompt": {
  "default": "Standard prompt...",
  "conditions": [
    {
      "if": "project_type == 'mobile_app'",
      "prompt": "Mobile-specific prompt..."
    }
  ]
}
```

### **Dynamic Extraction Rules:**
```json
"extraction_rules": [
  {
    "field": "requirements",
    "type": "nlp_extraction",
    "model": "custom_requirement_extractor"
  }
]
```

### **External Routing Functions:**
```json
"routing": {
  "type": "custom",
  "function": "my_custom_routing_logic"
}
```

## 📊 **Configuration Summary:**

| Aspect | Configurable | Location |
|--------|-------------|----------|
| **Node Prompts** | ✅ Yes | `nodes.*.system_prompt` |
| **Routing Logic** | ✅ Yes | `nodes.*.routing` |
| **State Updates** | ✅ Yes | `nodes.*.state_updates` |
| **Phase Sequence** | ✅ Yes | `phase_sequence` |
| **Extraction Rules** | ✅ Yes | `nodes.*.extraction_rules` |
| **Default Messages** | ✅ Yes | `nodes.*.default_message` |
| **Validation Rules** | ✅ Yes | Schema validation |

The configuration system makes your workflow completely **data-driven** rather than **code-driven**! 🎉