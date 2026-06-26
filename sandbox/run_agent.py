#!/usr/bin/env python3
import os
import sys
import signal
import subprocess
import time
from policy_engine import PolicyEngine

class SandboxAgent:
    def __init__(self):
        self.policy_engine = PolicyEngine()
        self.running = True
        self.setup_signal_handlers()
    
    def setup_signal_handlers(self):
        """Setup graceful shutdown handlers"""
        signal.signal(signal.SIGTERM, self.graceful_shutdown)
        signal.signal(signal.SIGINT, self.graceful_shutdown)
    
    def graceful_shutdown(self, signum, frame):
        """Handle shutdown signals"""
        print(f"Received signal {signum}, shutting down gracefully...")
        self.running = False
    
    def execute_safe_command(self, command: str) -> tuple:
        """Execute command with policy checks"""
        # Check policy before execution
        if not self.policy_engine.check_process_execution(command):
            return None, "Command blocked by policy"
        
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30,
                cwd="/tmp"
            )
            return result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            self.policy_engine.log_violation(f"Command timeout: {command}")
            return None, "Command timed out"
        except Exception as e:
            self.policy_engine.log_violation(f"Command error: {str(e)}")
            return None, str(e)
    
    def monitor_resources(self):
        """Monitor CPU and memory usage"""
        try:
            # Get current process info
            with open('/proc/self/status', 'r') as f:
                status = f.read()
            
            # Extract memory usage
            for line in status.split('\n'):
                if line.startswith('VmRSS:'):
                    memory_kb = int(line.split(':')[1].strip().split()[0])
                    memory_mb = memory_kb / 1024
                    
                    max_memory = self.policy_engine.policy["restrictions"]["processes"]["max_memory_mb"]
                    if memory_mb > max_memory:
                        self.policy_engine.log_violation(
                            f"Memory limit exceeded: {memory_mb}MB > {max_memory}MB"
                        )
                        return False
            return True
        except Exception as e:
            print(f"Resource monitoring error: {e}")
            return True
    
    def run_agent_task(self, task_code: str):
        """Run AI agent task in sandbox"""
        print("Starting AI agent task in zero-trust sandbox...")
        
        # Save task to temporary file
        task_file = "/tmp/agent_task.py"
        with open(task_file, 'w') as f:
            f.write(task_code)
        
        # Execute with monitoring
        start_time = time.time()
        output, error = self.execute_safe_command(f"python {task_file}")
        elapsed_time = time.time() - start_time
        
        # Check resource usage
        self.monitor_resources()
        
        # Log execution
        self.policy_engine.log_violation(
            f"Task executed in {elapsed_time:.2f}s, output length: {len(output or '')}"
        )
        
        return output, error
    
    def main_loop(self):
        """Main event loop for continuous monitoring"""
        print("Zero-Trust AI Sandbox started")
        print(f"Policy: {self.policy_engine.policy['name']}")
        
        while self.running:
            # Example: Monitor for new tasks
            task_file = "/tmp/new_task.txt"
            if os.path.exists(task_file):
                try:
                    with open(task_file, 'r') as f:
                        task_code = f.read()
                    
                    output, error = self.run_agent_task(task_code)
                    
                    # Clean up
                    os.remove(task_file)
                    
                    if output:
                        print(f"Output: {output[:200]}...")
                    if error:
                        print(f"Error: {error}")
                        
                except Exception as e:
                    print(f"Task processing error: {e}")
            
            time.sleep(1)
        
        print("Sandbox shutting down...")
        print(f"Audit trail entries: {len(self.policy_engine.get_audit_trail())}")

if __name__ == "__main__":
    agent = SandboxAgent()
    agent.main_loop()