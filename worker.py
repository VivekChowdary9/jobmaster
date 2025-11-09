"""
Worker Process Management
"""

import subprocess
import time
import threading
import signal
import sys
from typing import List
import os

from job_queue import JobState  # Import JobState


class Worker:
    def __init__(self, job_queue, worker_id: int, config):
        self.job_queue = job_queue
        self.worker_id = worker_id
        self.config = config
        self.running = False
        self.current_job = None
        self.thread = None
    
    def start(self):
        """Start the worker"""
        self.running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()
    
    def stop(self):
        """Stop the worker gracefully"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
    
    def _run(self):
        """Main worker loop"""
        while self.running:
            job = self.job_queue.get_pending_job()
            
            if job:
                self.current_job = job
                self._process_job(job)
                self.current_job = None
            else:
                # No jobs available, wait before checking again
                time.sleep(1)
    
    def _process_job(self, job):
        """Process a single job"""
        print(f"Worker {self.worker_id}: Processing job {job.id} - {job.command}")
        
        try:
            # Execute the command
            result = subprocess.run(
                job.command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=self.config.get("job_timeout", 300)
            )
            
            job.output = result.stdout + result.stderr
            job.exit_code = result.returncode
            
            if result.returncode == 0:
                # Job completed successfully
                job.update_state(JobState.COMPLETED)
                print(f"Worker {self.worker_id}: Job {job.id} completed successfully")
            else:
                # Job failed
                self._handle_failed_job(job)
                
        except subprocess.TimeoutExpired:
            job.output = "Job timed out"
            job.exit_code = -1
            self._handle_failed_job(job)
        except Exception as e:
            job.output = f"Execution error: {str(e)}"
            job.exit_code = -1
            self._handle_failed_job(job)
        
        # Update job in storage
        self.job_queue.update_job(job)
    
    def _handle_failed_job(self, job):
        """Handle job failure with retry logic"""
        job.attempts += 1
        print(f"Worker {self.worker_id}: Job {job.id} failed (attempt {job.attempts}/{job.max_retries})")
        
        if job.attempts >= job.max_retries:
            # Move to DLQ
            job.update_state(JobState.DEAD)
            print(f"Worker {self.worker_id}: Job {job.id} moved to DLQ")
        else:
            # Calculate backoff delay
            base_delay = self.config.get("backoff_base", 2)
            delay = base_delay ** job.attempts
            job.update_state(JobState.FAILED)
            print(f"Worker {self.worker_id}: Job {job.id} will retry after {delay}s")
            
            # Wait for backoff period
            time.sleep(delay)
            # Put job back to pending state
            job.update_state(JobState.PENDING)


class WorkerManager:
    def __init__(self, job_queue, config):
        self.job_queue = job_queue
        self.config = config
        self.workers: List[Worker] = []
        self.running = False
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        print(f"\nReceived signal {signum}, shutting down gracefully...")
        self.stop_all_workers()
        sys.exit(0)
    
    def start_workers(self, count: int = 1):
        """Start multiple workers"""
        if self.running:
            print("Workers are already running")
            return
        
        self.running = True
        for i in range(count):
            worker = Worker(self.job_queue, i + 1, self.config)
            worker.start()
            self.workers.append(worker)
            print(f"Started worker {i + 1}")
        
        print(f"Started {count} worker(s). Press Ctrl+C to stop.")
        
        # Keep main thread alive
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop_all_workers()
    
    def stop_all_workers(self):
        """Stop all workers gracefully"""
        self.running = False
        print("Stopping workers...")
        
        for worker in self.workers:
            worker.stop()
        
        self.workers.clear()
        print("All workers stopped")
    
    def get_worker_count(self) -> int:
        """Get number of active workers"""
        return len([w for w in self.workers if w.thread and w.thread.is_alive()])