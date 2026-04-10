"""
Configuration management and validation tools for workflow config
Supports both YAML and JSON formats
"""
import yaml
import json
import jsonschema
from typing import Dict, Any, List
from datetime import datetime

class WorkflowConfigManager:
    """Manager for workflow configuration validation and modification"""
    
    def __init__(self, config_path: str):
        self.config_path = config_path
        self.schema = self._get_config_schema()
    
    def _get_config_schema(self) -> Dict[str, Any]:
        """Define JSON schema for workflow configuration"""
        return {
            "type": "object",
            "required": ["workflow_config", "nodes", "phase_sequence"],
            "properties": {
                "workflow_config": {
                    "type": "object",
                    "required": ["name", "entry_point"],
                    "properties": {
                        "name": {"type": "string"},
                        "description": {"type": "string"},
                        "entry_point": {"type": "string"}
                    }
                },
                "nodes": {
                    "type": "object",
                    "patternProperties": {
                        "^[a-z_]+$": {
                            "type": "object",
                            "required": ["name", "description", "function"],
                            "properties": {
                                "name": {"type": "string"},
                                "description": {"type": "string"},
                                "function": {"type": "string"},
                                "system_prompt": {"type": "string"},
                                "default_message": {"type": "string"},
                                "routing": {
                                    "type": "object",
                                    "properties": {
                                        "type": {"enum": ["direct", "conditional", "end"]},
                                        "target": {"type": "string"},
                                        "conditions": {"type": "array"}
                                    }
                                }
                            }
                        }
                    }
                },
                "phase_sequence": {
                    "type": "array",
                    "items": {"type": "string"}
                }
            }
        }
    
    def validate_config(self) -> tuple[bool, List[str]]:
        """Validate the configuration file"""
        try:
            with open(self.config_path, 'r') as f:
                if self.config_path.endswith('.yaml') or self.config_path.endswith('.yml'):
                    config = yaml.safe_load(f)
                else:
                    config = json.load(f)
            
            # Schema validation
            jsonschema.validate(config, self.schema)
            
            # Additional business logic validation
            errors = []
            
            # Check if all nodes in phase_sequence exist
            node_ids = set(config["nodes"].keys())
            phase_sequence = config["phase_sequence"]
            
            for phase in phase_sequence:
                if phase not in node_ids:
                    errors.append(f"Phase '{phase}' in sequence not found in nodes")
            
            # Check if entry_point exists
            entry_point = config["workflow_config"]["entry_point"]
            if entry_point not in node_ids:
                errors.append(f"Entry point '{entry_point}' not found in nodes")
            
            # Check routing targets
            for node_id, node_config in config["nodes"].items():
                routing = node_config.get("routing", {})
                
                if routing.get("type") == "direct":
                    target = routing.get("target")
                    if target and target != "end" and target not in node_ids:
                        errors.append(f"Node '{node_id}' routes to non-existent target '{target}'")
                
                elif routing.get("type") == "conditional":
                    for condition in routing.get("conditions", []):
                        target = condition.get("target")
                        if target and target != "end" and target not in node_ids:
                            errors.append(f"Node '{node_id}' has conditional route to non-existent target '{target}'")
            
            return len(errors) == 0, errors
            
        except (json.JSONDecodeError, yaml.YAMLError) as e:
            return False, [f"Invalid format: {e}"]
        except jsonschema.ValidationError as e:
            return False, [f"Schema validation error: {e.message}"]
        except FileNotFoundError:
            return False, [f"Config file not found: {self.config_path}"]
        except Exception as e:
            return False, [f"Validation error: {e}"]
    
    def add_node(self, node_id: str, node_config: Dict[str, Any]) -> bool:
        """Add a new node to the configuration"""
        try:
            with open(self.config_path, 'r') as f:
                if self.config_path.endswith('.yaml') or self.config_path.endswith('.yml'):
                    config = yaml.safe_load(f)
                else:
                    config = json.load(f)
            
            # Add the node
            config["nodes"][node_id] = node_config
            
            # Validate the updated config
            jsonschema.validate(config, self.schema)
            
            # Save the updated config
            with open(self.config_path, 'w') as f:
                if self.config_path.endswith('.yaml') or self.config_path.endswith('.yml'):
                    yaml.safe_dump(config, f, default_flow_style=False, indent=2)
                else:
                    json.dump(config, f, indent=2)
            
            print(f"✅ Added node '{node_id}' to configuration")
            return True
            
        except Exception as e:
            print(f"❌ Failed to add node: {e}")
            return False
    
    def update_node(self, node_id: str, updates: Dict[str, Any]) -> bool:
        """Update an existing node in the configuration"""
        try:
            with open(self.config_path, 'r') as f:
                config = json.load(f)
            
            if node_id not in config["nodes"]:
                print(f"❌ Node '{node_id}' not found")
                return False
            
            # Apply updates
            self._deep_update(config["nodes"][node_id], updates)
            
            # Validate the updated config
            jsonschema.validate(config, self.schema)
            
            # Save the updated config
            with open(self.config_path, 'w') as f:
                json.dump(config, f, indent=2)
            
            print(f"✅ Updated node '{node_id}' in configuration")
            return True
            
        except Exception as e:
            print(f"❌ Failed to update node: {e}")
            return False
    
    def remove_node(self, node_id: str) -> bool:
        """Remove a node from the configuration"""
        try:
            with open(self.config_path, 'r') as f:
                config = json.load(f)
            
            if node_id not in config["nodes"]:
                print(f"❌ Node '{node_id}' not found")
                return False
            
            # Check if node is referenced anywhere
            errors = []
            
            # Check entry point
            if config["workflow_config"]["entry_point"] == node_id:
                errors.append(f"Cannot remove '{node_id}': it's the entry point")
            
            # Check phase sequence
            if node_id in config["phase_sequence"]:
                errors.append(f"Cannot remove '{node_id}': it's in phase_sequence")
            
            # Check routing targets
            for other_id, other_config in config["nodes"].items():
                if other_id == node_id:
                    continue
                    
                routing = other_config.get("routing", {})
                if routing.get("target") == node_id:
                    errors.append(f"Cannot remove '{node_id}': referenced by {other_id}")
                
                for condition in routing.get("conditions", []):
                    if condition.get("target") == node_id:
                        errors.append(f"Cannot remove '{node_id}': referenced by {other_id} condition")
            
            if errors:
                print("❌ Cannot remove node:")
                for error in errors:
                    print(f"   - {error}")
                return False
            
            # Remove the node
            del config["nodes"][node_id]
            
            # Save the updated config
            with open(self.config_path, 'w') as f:
                json.dump(config, f, indent=2)
            
            print(f"✅ Removed node '{node_id}' from configuration")
            return True
            
        except Exception as e:
            print(f"❌ Failed to remove node: {e}")
            return False
    
    def list_nodes(self) -> List[str]:
        """List all nodes in the configuration"""
        try:
            with open(self.config_path, 'r') as f:
                if self.config_path.endswith('.yaml') or self.config_path.endswith('.yml'):
                    config = yaml.safe_load(f)
                else:
                    config = json.load(f)
            return list(config["nodes"].keys())
        except:
            return []
    
    def get_node_info(self, node_id: str) -> Dict[str, Any]:
        """Get information about a specific node"""
        try:
            with open(self.config_path, 'r') as f:
                if self.config_path.endswith('.yaml') or self.config_path.endswith('.yml'):
                    config = yaml.safe_load(f)
                else:
                    config = json.load(f)
            return config["nodes"].get(node_id, {})
        except:
            return {}
    
    def backup_config(self) -> str:
        """Create a backup of the current configuration"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = f"{self.config_path}.backup_{timestamp}"
            
            with open(self.config_path, 'r') as source:
                with open(backup_path, 'w') as backup:
                    backup.write(source.read())
            
            print(f"✅ Config backed up to: {backup_path}")
            return backup_path
        except Exception as e:
            print(f"❌ Failed to create backup: {e}")
            return ""
    
    def _deep_update(self, base_dict: Dict, update_dict: Dict):
        """Deep update dictionary"""
        for key, value in update_dict.items():
            if isinstance(value, dict) and key in base_dict and isinstance(base_dict[key], dict):
                self._deep_update(base_dict[key], value)
            else:
                base_dict[key] = value

# CLI tool for configuration management
if __name__ == "__main__":
    import sys
    
    config_path = "workflow_config.yaml"  # Changed default to YAML
    manager = WorkflowConfigManager(config_path)
    
    if len(sys.argv) < 2:
        print("🔧 Workflow Configuration Manager")
        print("Usage:")
        print("  python config_manager.py validate")
        print("  python config_manager.py list")
        print("  python config_manager.py info <node_id>") 
        print("  python config_manager.py backup")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "validate":
        print("🔍 Validating configuration...")
        valid, errors = manager.validate_config()
        if valid:
            print("✅ Configuration is valid!")
        else:
            print("❌ Configuration has errors:")
            for error in errors:
                print(f"   - {error}")
    
    elif command == "list":
        print("📋 Available nodes:")
        nodes = manager.list_nodes()
        for node in nodes:
            print(f"   - {node}")
    
    elif command == "info" and len(sys.argv) > 2:
        node_id = sys.argv[2]
        info = manager.get_node_info(node_id)
        if info:
            print(f"ℹ️  Node '{node_id}':")
            print(f"   Name: {info.get('name', 'N/A')}")
            print(f"   Description: {info.get('description', 'N/A')}")
            print(f"   Function: {info.get('function', 'N/A')}")
            print(f"   Routing: {info.get('routing', {}).get('type', 'N/A')}")
        else:
            print(f"❌ Node '{node_id}' not found")
    
    elif command == "backup":
        manager.backup_config()
    
    else:
        print(f"❌ Unknown command: {command}")