"""
Example: Working with YAML configuration for workflow management
"""
from configurable_workflow import ConfigurableWorkflowEngine

def demonstrate_yaml_config():
    print("🎯 YAML Configuration Demonstration")
    print("=" * 50)
    
    # Load YAML configuration
    engine = ConfigurableWorkflowEngine('workflow_config.yaml')
    
    print(f"📋 Loaded configuration:")
    print(f"   Format: YAML")
    print(f"   Workflow: {engine.config['workflow_config']['name']}")
    print(f"   Version: {engine.config['workflow_config']['version']}")
    print(f"   Nodes: {len(engine.config['nodes'])}")
    
    # Show phase sequence
    phases = engine.config['phase_sequence']
    print(f"\n🔄 Conversation Flow:")
    for i, phase in enumerate(phases):
        arrow = " → " if i < len(phases) - 1 else ""
        print(f"   {i+1}. {phase.replace('_', ' ').title()}{arrow}", end="")
    print()
    
    # Show node details
    print(f"\n📝 Node Configuration Examples:")
    
    # Project Discovery node
    pd_node = engine.config['nodes']['project_discovery']
    print(f"\n   🔍 Project Discovery:")
    print(f"      System Prompt: {pd_node['system_prompt'][:60]}...")
    print(f"      Routing: {pd_node['routing']['type']}")
    print(f"      Conditions: {len(pd_node['routing']['conditions'])} conditions")
    print(f"      Extraction Rules: {len(pd_node['extraction_rules'])} rules")
    
    # Functional Requirements node
    fr_node = engine.config['nodes']['functional_requirements']
    print(f"\n   ⚙️ Functional Requirements:")
    print(f"      System Prompt: {fr_node['system_prompt'][:60]}...")
    print(f"      Routing: {fr_node['routing']['type']}")
    print(f"      Extraction Rules: {len(fr_node['extraction_rules'])} rules")
    
    # Show extraction configuration
    print(f"\n🔍 Extraction Configuration:")
    extraction = engine.config['extraction_config']
    print(f"   Project Types: {len(extraction['project_type_mapping'])} types")
    print(f"   Requirement Patterns: {list(extraction['requirement_patterns'].keys())}")
    print(f"   Priority Mapping: {list(extraction['priority_mapping'].keys())}")
    
    # Build workflow
    workflow = engine.get_workflow()
    print(f"\n✅ Workflow compiled successfully from YAML!")
    
    # Show environment support
    if 'environments' in engine.config:
        envs = list(engine.config['environments'].keys())
        print(f"\n🌍 Supported Environments: {envs}")
    
    print(f"\n💡 YAML Benefits:")
    print(f"   ✅ Human-readable and editable")
    print(f"   ✅ Supports comments and documentation")
    print(f"   ✅ Multi-line strings for prompts")
    print(f"   ✅ Hierarchical structure")
    print(f"   ✅ No escaping required for quotes")

def show_yaml_editing_examples():
    print(f"\n" + "=" * 50)
    print("📝 YAML Editing Examples")
    print("=" * 50)
    
    print("""
🎯 Example 1: Adding a new conversation phase

nodes:
  risk_assessment:
    name: Risk Assessment
    description: Identify and analyze project risks
    function: risk_assessment_node
    
    system_prompt: |
      You are conducting a risk assessment for the project.
      Focus on identifying:
      - Technical risks and mitigation strategies
      - Business risks and contingency plans
      - Resource risks and alternatives
      - Timeline risks and buffer requirements
      
      Ask specific questions about potential challenges.
    
    routing:
      type: direct
      target: validation
    
    extraction_rules:
      - field: risks
        type: risk_extraction
        categories: [technical, business, resource, timeline]

""")

    print("""
🎯 Example 2: Modifying routing conditions

nodes:
  project_discovery:
    routing:
      type: conditional
      conditions:
        - condition: message_count > 6      # Changed from 4
          target: stakeholder_identification
        - condition: has_project_type       # New condition
          target: stakeholder_identification  
        - condition: default
          target: project_discovery

""")

    print("""
🎯 Example 3: Environment-specific configuration

environments:
  development:
    routing_functions:
      route_project_discovery:
        parameters:
          threshold: 2    # Faster for development
      
  production:
    routing_functions:
      route_project_discovery:
        parameters:
          threshold: 8    # More thorough for production
          
  demo:
    nodes:
      introduction:
        default_message: |
          Welcome to the DEMO! This is a quick requirements gathering session.
          We'll move through the phases rapidly for demonstration purposes.

""")

def yaml_vs_json_comparison():
    print(f"\n" + "=" * 50)
    print("🆚 YAML vs JSON Comparison")
    print("=" * 50)
    
    print("""
JSON Configuration:
{
  "nodes": {
    "introduction": {
      "system_prompt": "You are welcoming users to the requirements elicitation process.\\nExplain the phases and set expectations.",
      "default_message": "Welcome to the Requirements Elicitation Assistant!\\n\\nWe'll work through several phases..."
    }
  }
}

YAML Configuration:
nodes:
  introduction:
    system_prompt: |
      You are welcoming users to the requirements elicitation process.
      Explain the phases and set expectations.
    
    default_message: |
      Welcome to the Requirements Elicitation Assistant!
      
      We'll work through several phases together:
      1. **Project Discovery** - Understanding your project goals
      2. **Stakeholder Identification** - Identifying who's involved
      ...

Benefits of YAML:
✅ No string escaping (\\n, \\", etc.)
✅ Multi-line strings with | and >
✅ Comments with # 
✅ More readable structure
✅ Better for version control diffs
✅ Easier for non-technical users to edit
""")

if __name__ == "__main__":
    demonstrate_yaml_config()
    show_yaml_editing_examples()
    yaml_vs_json_comparison()