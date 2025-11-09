#!/usr/bin/env python3
"""
Simple JobMaster CLI that definitely works
"""

import sys
import os
from storage import JSONStorage
from job_queue import JobQueue
from worker import WorkerManager
from config import Config

def main():
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python simple_jobmaster.py enqueue 'command'")
        print("  python simple_jobmaster.py list")
        print("  python simple_jobmaster.py status")
        print("  python simple_jobmaster.py worker start [count]")
        return
    
    command = sys.argv[1]
    storage = JSONStorage()
    job_queue = JobQueue(storage)
    config = Config()
    worker_manager = WorkerManager(job_queue, config.get_all())
    
    if command == "enqueue" and len(sys.argv) >= 3:
        cmd = sys.argv[2]
        max_retries = 3
        if len(sys.argv) >= 4 and sys.argv[3].startswith("--max-retries="):
            max_retries = int(sys.argv[3].split("=")[1])
        
        job_id = job_queue.enqueue(cmd, max_retries)
        print(f"Enqueued job {job_id}: {cmd}")
    
    elif command == "list":
        state = None
        if len(sys.argv) >= 3 and sys.argv[2].startswith("--state="):
            state = sys.argv[2].split("=")[1]
        
        jobs = job_queue.list_jobs(state)
        if not jobs:
            print("No jobs found")
            return
        
        for job in jobs:
            print(f"ID: {job.id}, Command: {job.command}, State: {job.state.value}")
    
    elif command == "status":
        stats = job_queue.get_stats()
        print(f"Total Jobs: {stats['total']}")
        print(f"Pending: {stats['pending']}")
        print(f"Processing: {stats['processing']}")
        print(f"Completed: {stats['completed']}")
        print(f"Failed: {stats['failed']}")
        print(f"DLQ: {stats['dead']}")
    
    elif command == "worker" and len(sys.argv) >= 3:
        if sys.argv[2] == "start":
            count = 1
            if len(sys.argv) >= 4:
                count = int(sys.argv[3])
            worker_manager.start_workers(count)
        elif sys.argv[2] == "stop":
            worker_manager.stop_all_workers()

if __name__ == "__main__":
    main()