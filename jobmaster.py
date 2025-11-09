#!/usr/bin/env python3
"""
JobMaster - CLI-based background job queue system
"""

import argparse
import sys
import json
from typing import Optional
from datetime import datetime

# Import our modules
from job_queue import JobQueue, JobState
from storage import JSONStorage
from worker import WorkerManager
from config import Config


class JobMasterCLI:
    def __init__(self):
        self.storage = JSONStorage()
        self.job_queue = JobQueue(self.storage)
        self.config = Config()
        self.worker_manager = WorkerManager(self.job_queue, self.config.get_all())
    
    def enqueue(self, command: str, max_retries: Optional[int] = None):
        """Enqueue a new job"""
        if max_retries is None:
            max_retries = self.config.get("max_retries", 3)
        
        job_id = self.job_queue.enqueue(command, max_retries)
        print(f"Enqueued job {job_id}: {command}")
        return job_id
    
    def start_workers(self, count: int = 1):
        """Start worker processes"""
        self.worker_manager.start_workers(count)
    
    def stop_workers(self):
        """Stop worker processes"""
        self.worker_manager.stop_all_workers()
    
    def status(self):
        """Show system status"""
        stats = self.job_queue.get_stats()
        active_workers = self.worker_manager.get_worker_count()
        config = self.config.get_all()
        
        print("=== JobMaster Status ===")
        print(f"Active Workers: {active_workers}")
        print(f"Total Jobs: {stats['total']}")
        print(f"Pending: {stats['pending']}")
        print(f"Processing: {stats['processing']}")
        print(f"Completed: {stats['completed']}")
        print(f"Failed: {stats['failed']}")
        print(f"Dead Letter Queue: {stats['dead']}")
        print("\n=== Configuration ===")
        for key, value in config.items():
            print(f"{key}: {value}")
    
    def list_jobs(self, state: Optional[str] = None):
        """List jobs"""
        jobs = self.job_queue.list_jobs(state)
        
        if not jobs:
            state_msg = f" with state '{state}'" if state else ""
            print(f"No jobs found{state_msg}")
            return
        
        print(f"=== Jobs{' - ' + state if state else ''} ===")
        for job in jobs:
            print(f"ID: {job.id}")
            print(f"Command: {job.command}")
            print(f"State: {job.state.value}")
            print(f"Attempts: {job.attempts}/{job.max_retries}")
            print(f"Created: {job.created_at}")
            if job.output:
                print(f"Output: {job.output[:100]}{'...' if len(job.output) > 100 else ''}")
            print("-" * 40)
    
    def dlq_list(self):
        """List DLQ jobs"""
        self.list_jobs("dead")
    
    def dlq_retry(self, job_id: str):
        """Retry a DLQ job"""
        success = self.job_queue.retry_dlq_job(job_id)
        if success:
            print(f"Job {job_id} moved from DLQ to pending queue")
        else:
            print(f"Job {job_id} not found in DLQ or invalid state")
    
    def config_set(self, key: str, value: str):
        """Set configuration value"""
        # Try to convert value to appropriate type
        try:
            if value.isdigit():
                value = int(value)
            elif value.lower() in ['true', 'false']:
                value = value.lower() == 'true'
        except ValueError:
            pass  # Keep as string
        
        self.config.set(key, value)
        print(f"Set {key} = {value}")
    
    def config_show(self):
        """Show all configuration"""
        config = self.config.get_all()
        print("=== Configuration ===")
        for key, value in config.items():
            print(f"{key}: {value}")


def main():
    cli = JobMasterCLI()
    parser = argparse.ArgumentParser(
        prog="jobmaster",
        description="JobMaster - Background Job Queue System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  jobmaster enqueue "sleep 2"
  jobmaster worker start --count 3
  jobmaster status
  jobmaster list --state pending
  jobmaster dlq list
  jobmaster config set max-retries 5
        """
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Command to execute")
    
    # Enqueue command - FIXED: use nargs='*' to capture the entire command
    enqueue_parser = subparsers.add_parser("enqueue", help="Add a new job to the queue")
    enqueue_parser.add_argument("command", nargs='*', help="Command to execute (use quotes for commands with spaces)")
    enqueue_parser.add_argument("--max-retries", type=int, help="Maximum retry attempts")
    
    # Worker commands
    worker_parser = subparsers.add_parser("worker", help="Worker management")
    worker_subparsers = worker_parser.add_subparsers(dest="worker_command")
    
    worker_start_parser = worker_subparsers.add_parser("start", help="Start workers")
    worker_start_parser.add_argument("--count", type=int, default=1, help="Number of workers to start")
    
    worker_subparsers.add_parser("stop", help="Stop workers gracefully")
    
    # Status command
    subparsers.add_parser("status", help="Show system status summary")
    
    # List command
    list_parser = subparsers.add_parser("list", help="List jobs")
    list_parser.add_argument("--state", choices=["pending", "processing", "completed", "failed", "dead"], 
                           help="Filter by state")
    
    # DLQ commands
    dlq_parser = subparsers.add_parser("dlq", help="Dead Letter Queue management")
    dlq_subparsers = dlq_parser.add_subparsers(dest="dlq_command")
    dlq_subparsers.add_parser("list", help="List DLQ jobs")
    
    dlq_retry_parser = dlq_subparsers.add_parser("retry", help="Retry a DLQ job")
    dlq_retry_parser.add_argument("job_id", help="Job ID to retry")
    
    # Config commands
    config_parser = subparsers.add_parser("config", help="Configuration management")
    config_subparsers = config_parser.add_subparsers(dest="config_command")
    
    config_set_parser = config_subparsers.add_parser("set", help="Set configuration value")
    config_set_parser.add_argument("key", help="Configuration key")
    config_set_parser.add_argument("value", help="Configuration value")
    
    config_subparsers.add_parser("show", help="Show configuration")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    try:
        if args.command == "enqueue":
            # Join the command parts back together
            command_str = " ".join(args.command)
            cli.enqueue(command_str, args.max_retries)
        
        elif args.command == "worker":
            if args.worker_command == "start":
                cli.start_workers(args.count)
            elif args.worker_command == "stop":
                cli.stop_workers()
        
        elif args.command == "status":
            cli.status()
        
        elif args.command == "list":
            cli.list_jobs(args.state)
        
        elif args.command == "dlq":
            if args.dlq_command == "list":
                cli.dlq_list()
            elif args.dlq_command == "retry":
                cli.dlq_retry(args.job_id)
        
        elif args.command == "config":
            if args.config_command == "set":
                cli.config_set(args.key, args.value)
            elif args.config_command == "show":
                cli.config_show()
    
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()