from sqlalchemy.orm import Session
from models import Question
import json

def create_sample_questions(db: Session):
    """Populate database with sample questions"""
    
    # Python Questions
    python_questions = [
        {
            "category": "python",
            "title": "CSV Data Processing",
            "description": "Process sales data and find top products by region.",
            "template": """Write a Python function that:
1. Reads a CSV file with columns: {columns}
2. Filters rows where region = '{region}'
3. Calculates total sales per product
4. Returns top {top_n} products with their totals

The CSV file will be provided as 'sales_{date}.csv'

Your function should handle missing values and invalid data gracefully.""",
            "parameters_schema": {
                "columns": {"type": "csv_columns", "num_columns": 4},
                "region": {"type": "region"},
                "top_n": {"type": "integer", "min": 3, "max": 5},
                "date": {"type": "date"}
            },
            "difficulty": "medium"
        },
        {
            "category": "python",
            "title": "Log File Parser",
            "description": "Parse server logs and extract error patterns.",
            "template": """Write a Python script that:
1. Reads a log file with format: '{log_format}'
2. Extracts all {error_type} errors
3. Counts occurrences per hour
4. Outputs a summary JSON file

Log file: 'server_{date}.log'

Include error handling for malformed log lines.""",
            "parameters_schema": {
                "log_format": {"type": "choice", "options": ["apache", "nginx", "custom"]},
                "error_type": {"type": "error_type"},
                "date": {"type": "date"}
            },
            "difficulty": "medium"
        }
    ]
    
    # Shell Scripting Questions
    shell_questions = [
        {
            "category": "shell",
            "title": "Log Rotation Script",
            "description": "Create a bash script to rotate and compress logs.",
            "template": """Write a bash script that:
1. Finds all .log files in /var/log/{service} older than {days} days
2. Compresses them with {compression}
3. Moves them to /backup/logs/
4. Logs all actions to /var/log/rotation.log

Requirements:
- Check if backup directory exists, create if not
- Handle errors gracefully
- Add timestamp to compressed files""",
            "parameters_schema": {
                "service": {"type": "choice", "options": ["nginx", "apache2", "mysql", "postgresql"]},
                "days": {"type": "integer", "min": 7, "max": 30},
                "compression": {"type": "choice", "options": ["gzip", "bzip2", "xz"]}
            },
            "difficulty": "medium"
        },
        {
            "category": "shell",
            "title": "System Monitoring",
            "description": "Create a monitoring script for system resources.",
            "template": """Write a bash script that:
1. Checks {metric} usage every {interval} seconds
2. Sends alert if usage exceeds {threshold}%
3. Logs to {log_file}
4. Runs continuously until stopped

The script should include:
- Proper signal handling (SIGTERM, SIGINT)
- PID file management
- Usage: ./monitor.sh start|stop|status""",
            "parameters_schema": {
                "metric": {"type": "choice", "options": ["CPU", "Memory", "Disk"]},
                "interval": {"type": "integer", "min": 5, "max": 60},
                "threshold": {"type": "integer", "min": 70, "max": 95},
                "log_file": {"type": "filename", "extension": "log"}
            },
            "difficulty": "hard"
        }
    ]
    
    # Terraform Questions
    terraform_questions = [
        {
            "category": "terraform",
            "title": "AWS Infrastructure",
            "description": "Write Terraform to provision AWS resources.",
            "template": """Write Terraform configuration that:
1. Creates an S3 bucket named '{bucket_name}'
2. Enables versioning and encryption
3. Creates a VPC with CIDR {vpc_cidr}
4. Launches an EC2 instance in {availability_zone}

Requirements:
- Use variables for all configurable values
- Output the bucket ARN and instance IP
- Add appropriate tags: {tags}""",
            "parameters_schema": {
                "bucket_name": {"type": "s3_bucket_name"},
                "vpc_cidr": {"type": "cidr_block"},
                "availability_zone": {"type": "aws_az"},
                "tags": {"type": "tags", "count": 3}
            },
            "difficulty": "medium"
        },
        {
            "category": "terraform",
            "title": "Multi-Tier Application",
            "description": "Create Terraform for a multi-tier application.",
            "template": """Write Terraform code for:
1. A load balancer ({lb_type})
2. Two web servers in different subnets
3. A database ({db_engine}) with private access
4. Security groups following principle of least privilege

Include:
- Remote state storage in {state_bucket}
- Module structure
- Environment-specific variables (dev/prod)""",
            "parameters_schema": {
                "lb_type": {"type": "choice", "options": ["ALB", "NLB"]},
                "db_engine": {"type": "choice", "options": ["MySQL", "PostgreSQL", "MongoDB"]},
                "state_bucket": {"type": "s3_bucket_name"}
            },
            "difficulty": "hard"
        }
    ]
    
    # Add all questions
    all_questions = python_questions + shell_questions + terraform_questions
    
    for q_data in all_questions:
        question = Question(
            category=q_data["category"],
            title=q_data["title"],
            description=q_data["description"],
            template=q_data["template"],
            parameters_schema=json.dumps(q_data["parameters_schema"]),
            difficulty=q_data["difficulty"]
        )
        db.add(question)
    
    db.commit()