import yaml
import os
from pathlib import Path

class ConfigManager:
    def __init__(self):
        self.policies_dir = Path("/etc/sandbox/policies")
    
    def show_current_policy(self):
        """Display current active policy"""
        policy_file = self.policies_dir / f"{os.getenv('SANDBOX_POLICY', 'default')}_policy.yaml"
        
        if policy_file.exists():
            with open(policy_file, 'r') as f:
                policy = yaml.safe_load(f)
            print(yaml.dump(policy, default_flow_style=False))
        else:
            print(f"Policy file not found: {policy_file}")
    
    def validate_policies(self):
        """Validate all policy files"""
        policy_files = list(self.policies_dir.glob("*_policy.yaml"))
        
        for policy_file in policy_files:
            try:
                with open(policy_file, 'r') as f:
                    policy = yaml.safe_load(f)
                
                # Basic validation
                required_keys = ['name', 'version', 'restrictions', 'actions']
                missing_keys = [key for key in required_keys if key not in policy]
                
                if missing_keys:
                    print(f"❌ {policy_file.name}: Missing keys: {missing_keys}")
                else:
                    print(f"✅ {policy_file.name}: Valid")
                    
            except yaml.YAMLError as e:
                print(f"❌ {policy_file.name}: YAML error: {e}")
            except Exception as e:
                print(f"❌ {policy_file.name}: Error: {e}")