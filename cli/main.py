#!/usr/bin/env python3
import argparse
import sys
import os
from config_manager import ConfigManager
from log_viewer import LogViewer

def main():
    parser = argparse.ArgumentParser(description='Zero-Trust AI Sandbox CLI')
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Start sandbox
    start_parser = subparsers.add_parser('start', help='Start the sandbox')
    start_parser.add_argument('--policy', choices=['default', 'strict', 'permissive'], 
                            default='default', help='Policy to use')
    
    # View logs
    log_parser = subparsers.add_parser('logs', help='View sandbox logs')
    log_parser.add_argument('--type', choices=['audit', 'falco', 'all'], 
                          default='all', help='Log type to view')
    log_parser.add_argument('--follow', action='store_true', help='Follow log output')
    
    # Check policy
    policy_parser = subparsers.add_parser('policy', help='Manage policies')
    policy_parser.add_argument('--show', action='store_true', help='Show current policy')
    policy_parser.add_argument('--validate', action='store_true', help='Validate policy files')
    
    # Status
    subparsers.add_parser('status', help='Check sandbox status')
    
    args = parser.parse_args()
    
    if args.command == 'start':
        start_sandbox(args.policy)
    elif args.command == 'logs':
        view_logs(args.type, args.follow)
    elif args.command == 'policy':
        manage_policy(args.show, args.validate)
    elif args.command == 'status':
        check_status()
    else:
        parser.print_help()

def start_sandbox(policy_name):
    """Start the sandbox with specified policy"""
    print(f"Starting sandbox with {policy_name} policy...")
    os.system(f"SANDBOX_POLICY={policy_name} docker-compose up -d")

def view_logs(log_type, follow):
    """View sandbox logs"""
    viewer = LogViewer()
    if log_type == 'all':
        viewer.show_all_logs(follow=follow)
    elif log_type == 'audit':
        viewer.show_audit_logs(follow=follow)
    elif log_type == 'falco':
        viewer.show_falco_logs(follow=follow)

def manage_policy(show, validate):
    """Manage sandbox policies"""
    manager = ConfigManager()
    if show:
        manager.show_current_policy()
    if validate:
        manager.validate_policies()

def check_status():
    """Check sandbox status"""
    os.system("docker-compose ps")
    os.system("docker stats ai-agent-sandbox --no-stream")

if __name__ == "__main__":
    main()