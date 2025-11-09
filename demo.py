"""
Demo Script for JobMaster
"""

import os
import time
import subprocess
import sys


def run_cmd(cmd_parts, description):
    """Run a command and print output"""
    print(f"\n{'='*60}")
    print(f"🚀 {description}")
    full_cmd = " ".join([sys.executable, "jobmaster.py"] + cmd_parts)
    print(f"Command: {full_cmd}")
    print('-'*60)
    
    result = subprocess.run(
        [sys.executable, "jobmaster.py"] + cmd_parts,
        capture_output=True,
        text=True
    )
    
    print(result.stdout)
    if result.stderr and "Error:" in result.stderr:
        print(f"STDERR: {result.stderr}")
    
    return result.returncode == 0


def main():
    print("🎬 JobMaster Demo")
    print("This demonstrates the JobMaster job queue system")
    
    # Clean up any existing data
    for file in ["jobmaster_jobs.json", "jobmaster_config.json"]:
        if os.path.exists(file):
            os.remove(file)
    
    print("\n1. Showing initial status:")
    run_cmd(["status"], "Initial System Status")
    
    print("\n2. Enqueueing test jobs:")
    run_cmd(["enqueue", "echo", "Hello World"], "Enqueue successful job")
    run_cmd(["enqueue", "sleep", "1"], "Enqueue sleep job")
    run_cmd(["enqueue", "ls", "-la"], "Enqueue directory listing")
    run_cmd(["enqueue", "invalid_command_123", "--max-retries", "2"], "Enqueue failing job with 2 retries")
    
    print("\n3. Showing all pending jobs:")
    run_cmd(["list", "--state", "pending"], "Pending Jobs")
    
    print("\n4. Setting configuration:")
    run_cmd(["config", "set", "max_retries", "3"], "Set max retries to 3")
    run_cmd(["config", "set", "backoff_base", "2"], "Set backoff base to 2")
    
    print("\n5. Showing current configuration:")
    run_cmd(["config", "show"], "Current Configuration")
    
    print("\n6. Showing system status with jobs:")
    run_cmd(["status"], "System Status with Jobs")
    
    print("\n" + "="*60)
    print("📋 DEMO INSTRUCTIONS:")
    print("="*60)
    print("\nTo see workers in action, open a NEW terminal and run:")
    print("  python jobmaster.py worker start --count 2")
    print("\nThen in this terminal, run these commands to check results:")
    print("  python jobmaster.py status")
    print("  python jobmaster.py list --state completed") 
    print("  python jobmaster.py dlq list")
    print("\nThe failing job will be retried 2 times then moved to DLQ")
    print("Other jobs will complete successfully")
    print("\nYou can also try manual commands:")
    print("  python jobmaster.py enqueue 'echo test'")
    print("  python jobmaster.py enqueue 'sleep 2'")
    print("  python jobmaster.py list --state pending")


if __name__ == "__main__":
    main()