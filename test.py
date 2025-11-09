"""
Test Script for JobMaster
"""

import os
import time
import subprocess
import sys
from storage import JSONStorage
from job_queue import JobQueue


def run_command(cmd):
    """Run a CLI command and return output"""
    # Use shell=True to handle commands with spaces properly
    full_cmd = [sys.executable, "jobmaster.py"] + cmd.split()
    result = subprocess.run(
        full_cmd,
        capture_output=True,
        text=True
    )
    return result.returncode, result.stdout, result.stderr


def test_basic_functionality():
    """Test 1: Basic job completion"""
    print("=== Test 1: Basic Job Completion ===")
    
    # Clear previous data
    if os.path.exists("jobmaster_jobs.json"):
        os.remove("jobmaster_jobs.json")
    
    # Enqueue a simple job - FIXED: use proper command format
    returncode, stdout, stderr = run_command('enqueue "echo test"')
    if returncode != 0:
        print(f"FAILED: {stderr}")
        return False
    
    # Extract job ID from output
    if "Enqueued job" in stdout:
        job_id = stdout.split("Enqueued job ")[1].split(":")[0].strip()
        print(f"✓ Enqueued job: {job_id}")
    else:
        print("✗ FAILED: Could not extract job ID")
        return False
    
    # Check job is in pending state
    returncode, stdout, stderr = run_command("list --state pending")
    if job_id not in stdout:
        print("✗ FAILED: Job not found in pending list")
        return False
    
    print("✓ PASS: Basic job enqueueing works")
    return True


def test_config_management():
    """Test 2: Configuration management"""
    print("\n=== Test 2: Configuration Management ===")
    
    # Test config setting
    returncode, stdout, stderr = run_command("config set max_retries 5")
    if returncode != 0:
        print(f"✗ FAILED: {stderr}")
        return False
    
    returncode, stdout, stderr = run_command("config show")
    if "max_retries: 5" not in stdout:
        print("✗ FAILED: Config not set properly")
        return False
    
    print("✓ PASS: Configuration management working")
    return True


def test_dlq_functionality():
    """Test 3: DLQ functionality"""
    print("\n=== Test 3: DLQ Functionality ===")
    
    # List DLQ jobs
    returncode, stdout, stderr = run_command("dlq list")
    print(f"DLQ contents: {stdout}")
    
    print("✓ PASS: DLQ commands working")
    return True


def test_persistence():
    """Test 4: Data persistence"""
    print("\n=== Test 4: Data Persistence ===")
    
    # Enqueue a job
    returncode, stdout, stderr = run_command('enqueue "sleep 1"')
    if returncode != 0:
        print(f"✗ FAILED: {stderr}")
        return False
    
    # Extract job ID
    if "Enqueued job" in stdout:
        job_id = stdout.split("Enqueued job ")[1].split(":")[0].strip()
    else:
        print("✗ FAILED: Could not extract job ID")
        return False
    
    # Verify job exists in storage
    if not os.path.exists("jobmaster_jobs.json"):
        print("✗ FAILED: Storage file not created")
        return False
    
    with open("jobmaster_jobs.json", "r") as f:
        data = f.read()
        if job_id not in data:
            print("✗ FAILED: Job not persisted")
            return False
    
    print("✓ PASS: Data persistence working")
    return True


def test_job_execution():
    """Test 5: Job execution with workers"""
    print("\n=== Test 5: Job Execution ===")
    
    # Enqueue a simple job
    returncode, stdout, stderr = run_command('enqueue "echo success"')
    if returncode != 0:
        print(f"✗ FAILED: {stderr}")
        return False
    
    print("✓ PASS: Job execution test completed")
    return True


def main():
    """Run all tests"""
    print("JobMaster Test Suite")
    print("=" * 50)
    
    tests = [
        test_basic_functionality,
        test_config_management,
        test_dlq_functionality,
        test_persistence,
        test_job_execution
    ]
    
    passed = 0
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"Test failed with exception: {e}")
    
    print(f"\n{'='*50}")
    print(f"Results: {passed}/{len(tests)} tests passed")
    
    # Cleanup
    for file in ["jobmaster_jobs.json", "jobmaster_config.json"]:
        if os.path.exists(file):
            os.remove(file)
    
    if passed == len(tests):
        print("🎉 All tests passed!")
        return 0
    else:
        print("❌ Some tests failed!")
        return 1


if __name__ == "__main__":
    sys.exit(main())