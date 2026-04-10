# Requirements Elicitation System - YAML Configuration Guide

## Overview

This system provides a configuration-driven approach to requirements elicitation conversations using LangGraph. The entire conversation flow, prompts, and logic are defined in YAML configuration files, making it easy to modify without changing code.

## Quick Start

1. **Run the system:**
   ```bash
   # Test the YAML configuration
   python configurable_workflow.py
   
   # Start the FastAPI backend
   python main.py
   
   # Open LangGraph Studio
   langsmith studio
   ```

2. **Validate configuration:**
   ```bash
   python config_manager.py validate
   python config_manager.py list
   python config_manager.py info
   ```

3. **Try the YAML examples:**
   ```bash
   python yaml_config_example.py
   ```

## Configuration Structure

### Main Configuration File: `workflow_config.yaml`

```yaml
workflow_config:
  name: requirements_elicitation
  version: "1.0"
  description: Guided requirements elicitation conversation

# Conversation flow order
phase_sequence:
  - introduction
  - project_discovery
  - stakeholder_identification
  - functional_requirements
  - non_functional_requirements
  - validation
  - documentation

# Node definitions
nodes:
  node_name:
    name: Human-readable name
    description: What this phase does
    function: Python function name
    system_prompt: | 
      Multi-line system prompt
      with proper formatting
    routing:
      type: conditional|direct
      conditions: [...]
    extraction_rules: [...]
```

## Key Benefits of YAML Configuration

### 1. Human-Readable Format
- **Before (JSON):** `"system_prompt": "You are a helpful assistant.\\nAsk questions about..."`
- **After (YAML):**
  ```yaml
  system_prompt: |
    You are a helpful assistant.
    Ask questions about the project requirements.
  ```

### 2. Multi-line Strings
Perfect for conversation prompts:
```yaml
system_prompt: |
  You are conducting stakeholder identification.
  
  Your goal is to identify all key stakeholders including:
  - Primary users and customers
  - Business sponsors and decision makers
  - Technical teams and implementers
  - External partners and vendors
  
  Ask specific questions to uncover the complete stakeholder ecosystem.
```

### 3. Comments and Documentation
```yaml
nodes:
  project_discovery:
    # This phase establishes the foundation for all requirements
    # Should gather high-level goals and constraints
    system_prompt: |
      Focus on understanding the big picture...
    
    routing:
      type: conditional
      conditions:
        # Move on when we have enough project context
        - condition: message_count > 4
          target: stakeholder_identification
```

### 4. Environment-Specific Configuration
```yaml
environments:
  development:
    # Faster routing for development
    routing_functions:
      route_project_discovery:
        parameters:
          threshold: 2
          
  production:
    # More thorough for production
    routing_functions:
      route_project_discovery:
        parameters:
          threshold: 6
```

## Configuration Management

### CLI Commands

```bash
# Validate configuration
python config_manager.py validate

# List all nodes
python config_manager.py list

# Show configuration info
python config_manager.py info

# Create backup
python config_manager.py backup

# Restore from backup (if implemented)
python config_manager.py restore backup_20231125_143022.yaml
```

### Modifying the Workflow

1. **Edit `workflow_config.yaml`** directly in your editor
2. **Validate changes:** `python config_manager.py validate`
3. **Test the workflow:** `python configurable_workflow.py`
4. **Restart services** if running

## Common Configuration Tasks

### Adding a New Conversation Phase

1. **Add to phase_sequence:**
   ```yaml
   phase_sequence:
     - introduction
     - project_discovery
     - risk_assessment  # New phase
     - stakeholder_identification
     # ... rest of sequence
   ```

2. **Define the new node:**
   ```yaml
   nodes:
     risk_assessment:
       name: Risk Assessment
       description: Identify and analyze project risks
       function: risk_assessment_node
       system_prompt: |
         You are conducting a risk assessment...
       routing:
         type: direct
         target: stakeholder_identification
       extraction_rules:
         - field: risks
           type: risk_extraction
   ```

3. **Update routing in previous phase:**
   ```yaml
   nodes:
     project_discovery:
       routing:
         type: conditional
         conditions:
           - condition: message_count > 4
             target: risk_assessment  # Changed from stakeholder_identification
   ```

### Modifying Conversation Prompts

Simply edit the `system_prompt` in YAML:
```yaml
nodes:
  introduction:
    system_prompt: |
      Welcome to our enhanced Requirements Elicitation Assistant!
      
      I'm here to guide you through a comprehensive requirements 
      gathering process that will help ensure your project's success.
      
      We'll cover these areas:
      • Project goals and constraints
      • Stakeholder identification
      • Functional requirements
      • Performance and quality requirements
      • Risk assessment and mitigation
      • Documentation and validation
```

### Adjusting Routing Logic

```yaml
nodes:
  project_discovery:
    routing:
      type: conditional
      conditions:
        # Multiple conditions for more sophisticated routing
        - condition: has_complete_project_info
          target: stakeholder_identification
        - condition: message_count > 8
          target: stakeholder_identification
        - condition: user_says_ready
          target: stakeholder_identification
        - condition: default
          target: project_discovery
```

## Architecture Overview

### Core Components

1. **configurable_workflow.py** - Dynamic workflow engine that builds LangGraph workflows from YAML
2. **workflow_config.yaml** - Master configuration defining the entire conversation flow
3. **config_manager.py** - CLI tools for configuration management and validation
4. **main.py** - FastAPI backend for production conversation management
5. **langgraph.json** - LangGraph Studio configuration

### Data Flow

```
YAML Config → ConfigurableWorkflowEngine → LangGraph Workflow → FastAPI/Studio
```

### Development Workflow

1. **Edit YAML configuration**
2. **Validate with config_manager.py**
3. **Test with configurable_workflow.py**
4. **View in LangGraph Studio**
5. **Deploy with main.py**

## Advanced Features

### Environment Overrides
```yaml
environments:
  demo:
    phase_sequence:
      - introduction
      - project_discovery
      - documentation  # Skip intermediate phases for demo
    
    nodes:
      project_discovery:
        routing:
          type: direct
          target: documentation
```

### Custom Extraction Rules
```yaml
extraction_rules:
  - field: requirements
    type: functional_requirement_extraction
    categories: [user_interface, business_logic, data_management]
    validation:
      min_count: 3
      max_count: 20
```

### Dynamic Routing Functions
```yaml
routing_functions:
  route_based_on_complexity:
    parameters:
      simple_threshold: 3
      complex_threshold: 10
    conditions:
      - condition: requirement_count < simple_threshold
        target: validation
      - condition: requirement_count > complex_threshold
        target: detailed_analysis
      - condition: default
        target: functional_requirements
```

## Troubleshooting

### Common Issues

1. **YAML Syntax Errors:**
   - Use `python config_manager.py validate` to check syntax
   - Common issues: indentation, missing colons, unescaped quotes

2. **Routing Not Working:**
   - Check condition syntax in routing configuration
   - Verify target nodes exist in the configuration
   - Use `python config_manager.py list` to see all available nodes

3. **Extraction Rules Failing:**
   - Verify extraction rule field names match expected schema
   - Check that extraction types are implemented in the workflow engine

4. **Environment Variables:**
   - Ensure `.env` file has `OPENAI_API_KEY=your_key_here` (no quotes)
   - Check that `python-dotenv` is installed

### Getting Help

- **Validate configuration:** `python config_manager.py validate`
- **View configuration:** `python config_manager.py info`
- **Test workflow:** `python configurable_workflow.py`
- **Check logs:** Look for detailed error messages in terminal output

## Migration from JSON

If you have an existing JSON configuration:

1. **Manual conversion** using the YAML format examples above
2. **Online converters** (be careful with multi-line strings)
3. **The config_manager.py** will support both formats during transition

The system automatically detects file format based on extension (.yaml/.yml vs .json).

## Best Practices

1. **Use descriptive comments** to document complex routing logic
2. **Multi-line strings** for all prompts and messages
3. **Consistent indentation** (2 spaces recommended)
4. **Environment-specific configs** for different deployment scenarios
5. **Regular validation** with config_manager.py during development
6. **Version control** your YAML configurations
7. **Backup configurations** before major changes

## Next Steps

- **Customize** the workflow by editing `workflow_config.yaml`
- **Add new phases** by following the configuration patterns
- **Integrate** with your existing systems using the FastAPI backend
- **Visualize** and debug using LangGraph Studio
- **Deploy** using the production-ready FastAPI server