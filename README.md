# JobMaster - Background Job Queue System

A production-grade CLI-based background job queue system with worker processes, exponential backoff retries, and Dead Letter Queue (DLQ) support.

## Features

- ✅ Job enqueueing and management
- ✅ Multiple worker processes
- ✅ Exponential backoff retry mechanism
- ✅ Dead Letter Queue (DLQ) for failed jobs
- ✅ Persistent job storage (JSON)
- ✅ Configurable retry count and backoff base
- ✅ Graceful worker shutdown
- ✅ CLI interface with comprehensive commands

## 📹 Demo & Video

[Output Demo](https://drive.google.com/file/d/1w8ww3nXsLXJRMKA8ENe4n2MYbXx5KL0I/view?usp=sharing)

## Quick Start

### Installation

1. Download all JobMaster files to a directory
2. Ensure you have Python 3.6+ installed
3. No external dependencies required!

### Basic Usage

```bash
# Enqueue a job
python jobmaster.py enqueue "echo Hello World"

# Start workers (run in separate terminal)
python jobmaster.py worker start --count 3

# Check status
python jobmaster.py status

# List pending jobs
python jobmaster.py list --state pending

# List DLQ jobs
python jobmaster.py dlq list

# Retry a DLQ job
python jobmaster.py dlq retry <job_id>

# Set configuration
python jobmaster.py config set max_retries 5
python jobmaster.py config set backoff_base 3

# Show configuration
python jobmaster.py config show
