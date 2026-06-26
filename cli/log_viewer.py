import json
import os
from pathlib import Path
from datetime import datetime

class LogViewer:
    def __init__(self):
        self.logs_dir = Path("./logs")
    
    def show_audit_logs(self, follow=False):
        """Display audit trail logs"""
        audit_file = self.logs_dir / "audit_trail.jsonl"
        
        if not audit_file.exists():
            print("No audit logs found")
            return
        
        with open(audit_file, 'r') as f:
            lines = f.readlines()
        
        for line in lines:
            try:
                entry = json.loads(line.strip())
                timestamp = entry.get('timestamp', 'Unknown')
                violation = entry.get('violation', 'Unknown')
                hash_val = entry.get('hash', '')[:16] + "..."
                
                print(f"[{timestamp}] {violation}")
                print(f"  Hash: {hash_val}")
                print()
            except json.JSONDecodeError:
                continue
    
    def show_falco_logs(self, follow=False):
        """Display Falco security logs"""
        falco_file = self.logs_dir / "falco_events.log"
        
        if not falco_file.exists():
            print("No Falco logs found")
            return
        
        with open(falco_file, 'r') as f:
            lines = f.readlines()
        
        for line in lines[-50:]:  # Show last 50 entries
            if line.strip():
                print(line.strip())
    
    def show_all_logs(self, follow=False):
        """Display all available logs"""
        print("=== AUDIT TRAIL ===")
        self.show_audit_logs(follow)
        
        print("\n=== FALCO EVENTS ===")
        self.show_falco_logs(follow)