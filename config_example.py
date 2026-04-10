"""
Example: How to modify workflow configuration programmatically
"""
from configurable_workflow import ConfigurableWorkflowEngine

# Load the configuration engine
engine = ConfigurableWorkflowEngine('workflow_config.json')

print("🔧 Original Configuration:")
print(f"   Nodes: {list(engine.config['nodes'].keys())}")
print(f"   Entry Point: {engine.config['workflow_config']['entry_point']}")

# Example 1: Update system prompt for a node
new_prompt_update = {
    "nodes": {
        "project_discovery": {
            "system_prompt": "You are an expert business analyst with 15+ years of experience. Your goal is to understand the project deeply by asking insightful questions about:\n- Business objectives and success criteria\n- Target market and user personas\n- Technical constraints and preferences\n- Budget and timeline expectations\n- Stakeholder dynamics and decision-making processes\n\nBe thorough but efficient in your questioning."
        }
    }
}

# Apply the update
engine.update_config(new_prompt_update)
print("\n✅ Updated project discovery prompt")

# Example 2: Modify routing conditions
routing_update = {
    "nodes": {
        "functional_requirements": {
            "routing": {
                "type": "conditional",
                "conditions": [
                    {
                        "condition": "message_count > 15",  # Changed from 12 to 15
                        "target": "non_functional_requirements"
                    },
                    {
                        "condition": "default",
                        "target": "functional_requirements"
                    }
                ]
            }
        }
    }
}

engine.update_config(routing_update)
print("✅ Updated functional requirements routing threshold")

# Example 3: Add extraction rules
extraction_update = {
    "nodes": {
        "project_discovery": {
            "extraction_rules": [
                {
                    "field": "project_context.project_type",
                    "patterns": ["web app", "website", "online"],
                    "value": "web_application"
                },
                {
                    "field": "project_context.project_type", 
                    "patterns": ["mobile", "app", "android", "ios"],
                    "value": "mobile_app"
                },
                {
                    "field": "project_context.budget_range",
                    "patterns": ["$", "budget", "cost"],
                    "type": "budget_extraction"
                }
            ]
        }
    }
}

engine.update_config(extraction_update)
print("✅ Added extraction rules for project discovery")

# Build the updated workflow
updated_workflow = engine.get_workflow()
print("\n🚀 Workflow rebuilt with new configuration!")

# Show the updated config
print("\n📋 Updated Configuration Summary:")
for node_id, node_config in engine.config['nodes'].items():
    routing_type = node_config.get('routing', {}).get('type', 'none')
    has_extraction = len(node_config.get('extraction_rules', [])) > 0
    print(f"   {node_id}: routing={routing_type}, extraction_rules={has_extraction}")

print("\n💡 Configuration changes applied successfully!")
print("   The workflow will use the new logic on next execution.")

# Example 4: Create a variant configuration
variant_config = {
    "workflow_config": {
        "name": "requirements_elicitation_detailed",
        "description": "Enhanced requirements elicitation with detailed analysis"
    },
    "nodes": {
        "technical_analysis": {
            "name": "Technical Analysis",
            "description": "Deep dive into technical requirements and architecture",
            "function": "technical_analysis_node",
            "system_prompt": "You are analyzing technical requirements. Focus on:\n- System architecture and design patterns\n- Technology stack preferences\n- Integration requirements\n- Performance and scalability needs\n- Security and compliance requirements",
            "routing": {
                "type": "direct",
                "target": "validation"
            }
        }
    }
}

print("\n🎯 Example: You can create workflow variants by:")
print("   1. Modifying the configuration programmatically")
print("   2. Saving different config files")
print("   3. Switching configurations at runtime")
print("   4. A/B testing different conversation flows")

if __name__ == "__main__":
    print("\n" + "="*50)
    print("Configuration-Driven Workflow System")
    print("="*50)
    print("✅ All workflow logic is now externalized to JSON config")
    print("✅ No code changes needed for flow modifications")
    print("✅ Easy A/B testing of different conversation strategies")
    print("✅ Business teams can modify workflows directly")
    print("="*50)