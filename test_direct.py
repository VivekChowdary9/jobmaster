#!/usr/bin/env python3
"""
Direct test of JobMaster without CLI issues
"""

import os
from storage import JSONStorage
from job_queue import JobQueue

# Clean up any existing files
for f in ["jobmaster_jobs.json", "jobmaster_config.json"]:
    if os.path.exists(f):
        os.remove(f)

print("=== Direct JobMaster Test ===")

# Test directly
storage = JSONStorage()
job_queue = JobQueue(storage)

print("\n1. Enqueueing jobs directly...")
job1 = job_queue.enqueue("echo Hello World")
print(f"Job 1 ID: {job1}")

job2 = job_queue.enqueue("sleep 2")
print(f"Job 2 ID: {job2}")

job3 = job_queue.enqueue("invalid_command", 2)
print(f"Job 3 ID: {job3}")

print("\n2. Checking storage...")
jobs = storage.load_jobs()
print(f"Total jobs in storage: {len(jobs)}")
for job_id, job_data in jobs.items():
    print(f"  - {job_id}: {job_data['command']}")

print("\n3. Testing job retrieval...")
pending_jobs = job_queue.list_jobs("pending")
print(f"Pending jobs: {len(pending_jobs)}")
for job in pending_jobs:
    print(f"  - {job.id}: {job.command}")

print("\n4. Testing status...")
stats = job_queue.get_stats()
print(f"Total: {stats['total']}")
print(f"Pending: {stats['pending']}")
print(f"Processing: {stats['processing']}")

print("\n✅ Direct test completed successfully!")
print("\nNow you can start workers with: python jobmaster.py worker start --count 2")