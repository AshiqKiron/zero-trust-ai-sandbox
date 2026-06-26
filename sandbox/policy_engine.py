import yaml
import json
import hashlib
from datetime import datetime
from typing import Dict, List, Optional

class PolicyEngine:
    def __init__(self, policy_file: str = "/etc/sandbox/policies/default_policy.yaml"):
        self.policy = self.load_policy(policy_file)
        self.audit_trail = []
        
    def load_policy(self, policy_file: str) -> Dict:
        """Load policy from YAML file"""
        try:
            with open(policy_file, 'r') as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            return self.get_default_policy()
    
    def get_default_policy(self) -> Dict:
        """Return default restrictive policy"""
        return {
            "name": "default",
            "version": "1.0",
            "restrictions": {
                "filesystem": {
                    "readonly_paths": ["/", "/etc", "/usr", "/bin"],
                    "writable_paths": ["/tmp", "/var/tmp", "/app"],
                    "blocked_patterns": ["*.exe", "*.dll", "*.bat"]
                },
                "network": {
                    "allow_egress": False,
                    "allowed_domains": [],
                    "blocked_ports": [22, 23, 3389],
                    "max_connections": 10
                },
                "processes": {
                    "blocked_commands": ["rm -rf /", "mkfs", "dd if=/dev/zero"],
                    "max_cpu_percent": 80,
                    "max_memory_mb": 512
                },
                "syscalls": {
                    "blocked_syscalls": ["ptrace", "mount", "umount", "reboot"],
                    "monitored_syscalls": ["open", "connect", "execve"]
                }
            },
            "actions": {
                "on_violation": "kill_and_alert",
                "alert_channels": ["log", "stdout"],
                "auto_kill_timeout_seconds": 5
            }
        }
    
    def check_filesystem_access(self, path: str, operation: str) -> bool:
        """Check if filesystem access is allowed"""
        restrictions = self.policy["restrictions"]["filesystem"]
        
        # Check if path is in readonly areas
        for readonly_path in restrictions["readonly_paths"]:
            if path.startswith(readonly_path):
                if operation in ["write", "delete", "modify"]:
                    self.log_violation(f"Write attempt to readonly path: {path}")
                    return False
        
        # Check blocked patterns
        for pattern in restrictions["blocked_patterns"]:
            if path.endswith(pattern.replace("*", "")):
                self.log_violation(f"Blocked file pattern accessed: {path}")
                return False
        
        return True
    
    def check_network_access(self, destination: str, port: int) -> bool:
        """Check if network access is allowed"""
        restrictions = self.policy["restrictions"]["network"]
        
        if not restrictions["allow_egress"]:
            self.log_violation(f"Egress blocked to {destination}:{port}")
            return False
        
        if port in restrictions["blocked_ports"]:
            self.log_violation(f"Blocked port access: {port}")
            return False
        
        return True
    
    def check_process_execution(self, command: str) -> bool:
        """Check if process execution is allowed"""
        restrictions = self.policy["restrictions"]["processes"]
        
        for blocked_cmd in restrictions["blocked_commands"]:
            if blocked_cmd in command:
                self.log_violation(f"Blocked command execution: {command}")
                return False
        
        return True
    
    def log_violation(self, message: str):
        """Log policy violation with hash chain"""
        entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "violation": message,
            "policy": self.policy["name"]
        }
        
        # Create hash chain
        if self.audit_trail:
            previous_hash = self.audit_trail[-1].get("hash", "")
        else:
            previous_hash = "genesis"
        
        entry_data = json.dumps(entry, sort_keys=True)
        entry["hash"] = hashlib.sha256((previous_hash + entry_data).encode()).hexdigest()
        entry["previous_hash"] = previous_hash
        
        self.audit_trail.append(entry)
        
        # Write to audit log
        self.write_audit_log(entry)
    
    def write_audit_log(self, entry: Dict):
        """Write audit entry to log file"""
        log_file = "/var/log/sandbox/audit_trail.jsonl"
        try:
            with open(log_file, 'a') as f:
                f.write(json.dumps(entry) + '\n')
        except Exception as e:
            print(f"Failed to write audit log: {e}")
    
    def get_audit_trail(self) -> List[Dict]:
        """Return complete audit trail"""
        return self.audit_trail.copy()