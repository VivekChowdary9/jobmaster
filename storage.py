"""
Persistent Storage
"""

import json
import os
from typing import Dict, Any


class JSONStorage:
    def __init__(self, file_path: str = "jobmaster_jobs.json"):
        self.file_path = file_path
        self._ensure_storage_file()
    
    def _ensure_storage_file(self):
        """Create storage file if it doesn't exist"""
        if not os.path.exists(self.file_path):
            with open(self.file_path, 'w') as f:
                json.dump({}, f)
    
    def load_jobs(self) -> Dict[str, Any]:
        """Load jobs from storage file"""
        try:
            with open(self.file_path, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {}
    
    def save_jobs(self, jobs: Dict[str, Any]):
        """Save jobs to storage file"""
        with open(self.file_path, 'w') as f:
            json.dump(jobs, f, indent=2)
    
    def clear_all_jobs(self):
        """Clear all jobs (for testing)"""
        with open(self.file_path, 'w') as f:
            json.dump({}, f)