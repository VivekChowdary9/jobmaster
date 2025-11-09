"""
Job Queue Management
"""

import json
import time
import uuid
from datetime import datetime
from enum import Enum
from typing import List, Dict, Optional
import threading


class JobState(Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    DEAD = "dead"


class Job:
    def __init__(self, id: str, command: str, max_retries: int = 3):
        self.id = id
        self.command = command
        self.state = JobState.PENDING
        self.attempts = 0
        self.max_retries = max_retries
        self.created_at = datetime.utcnow().isoformat()
        self.updated_at = self.created_at
        self.output = ""
        self.exit_code = None
        
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "command": self.command,
            "state": self.state.value,
            "attempts": self.attempts,
            "max_retries": self.max_retries,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "output": self.output,
            "exit_code": self.exit_code
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Job':
        job = cls(data["id"], data["command"], data.get("max_retries", 3))
        job.state = JobState(data["state"])
        job.attempts = data["attempts"]
        job.created_at = data["created_at"]
        job.updated_at = data["updated_at"]
        job.output = data.get("output", "")
        job.exit_code = data.get("exit_code")
        return job
    
    def update_state(self, state: JobState):
        self.state = state
        self.updated_at = datetime.utcnow().isoformat()


class JobQueue:
    def __init__(self, storage):
        self.storage = storage
        self.lock = threading.Lock()
    
    def enqueue(self, command: str, max_retries: int = 3) -> str:
        """Add a new job to the queue"""
        job_id = str(uuid.uuid4())[:8]
        job = Job(job_id, command, max_retries)
        
        with self.lock:
            jobs = self.storage.load_jobs()
            jobs[job_id] = job.to_dict()
            self.storage.save_jobs(jobs)
        
        return job_id
    
    def get_pending_job(self) -> Optional[Job]:
        """Get next pending job (with locking for processing)"""
        with self.lock:
            jobs = self.storage.load_jobs()
            
            for job_data in jobs.values():
                if job_data["state"] == JobState.PENDING.value:
                    job = Job.from_dict(job_data)
                    job.update_state(JobState.PROCESSING)
                    jobs[job.id] = job.to_dict()
                    self.storage.save_jobs(jobs)
                    return job
            
            return None
    
    def update_job(self, job: Job):
        """Update job in storage"""
        with self.lock:
            jobs = self.storage.load_jobs()
            jobs[job.id] = job.to_dict()
            self.storage.save_jobs(jobs)
    
    def get_job(self, job_id: str) -> Optional[Job]:
        """Get job by ID"""
        jobs = self.storage.load_jobs()
        job_data = jobs.get(job_id)
        if job_data:
            return Job.from_dict(job_data)
        return None
    
    def list_jobs(self, state: Optional[str] = None) -> List[Job]:
        """List jobs, optionally filtered by state"""
        jobs = self.storage.load_jobs()
        job_objects = [Job.from_dict(job_data) for job_data in jobs.values()]
        
        if state:
            job_objects = [job for job in job_objects if job.state.value == state]
        
        return sorted(job_objects, key=lambda x: x.created_at)
    
    def get_stats(self) -> Dict[str, int]:
        """Get queue statistics"""
        jobs = self.storage.load_jobs()
        stats = {
            "total": len(jobs),
            "pending": 0,
            "processing": 0,
            "completed": 0,
            "failed": 0,
            "dead": 0
        }
        
        for job_data in jobs.values():
            state = job_data["state"]
            if state in stats:
                stats[state] += 1
        
        return stats
    
    def retry_dlq_job(self, job_id: str) -> bool:
        """Retry a job from DLQ"""
        with self.lock:
            jobs = self.storage.load_jobs()
            job_data = jobs.get(job_id)
            
            if not job_data or job_data["state"] != JobState.DEAD.value:
                return False
            
            job = Job.from_dict(job_data)
            job.state = JobState.PENDING
            job.attempts = 0
            job.updated_at = datetime.utcnow().isoformat()
            
            jobs[job_id] = job.to_dict()
            self.storage.save_jobs(jobs)
            return True