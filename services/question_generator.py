"""
Question generation service for the Technical Interview Platform
Handles parameter randomization and template substitution
"""

import json
import random
import string
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
from sqlalchemy.orm import Session

from database.models import Question, Session as SessionModel

class QuestionGenerator:
    """Service for generating randomized questions with parameter substitution"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_random_question(self, category: Optional[str] = None) -> Optional[Question]:
        """Get a random active question, optionally filtered by category"""
        query = self.db.query(Question).filter(Question.is_active == True)
        
        if category:
            query = query.filter(Question.category == category)
        
        questions = query.all()
        
        if not questions:
            return None
        
        return random.choice(questions)
    
    def generate_parameters(self, schema: Dict[str, Any]) -> Dict[str, Any]:
        """Generate random parameters based on the schema"""
        parameters = {}
        
        for param_name, param_config in schema.items():
            param_type = param_config.get('type')
            
            if param_type == 'csv_columns':
                count = param_config.get('num_columns', 4)
                parameters[param_name] = self._generate_csv_columns(count)
            
            elif param_type == 'region':
                parameters[param_name] = self._generate_region()
            
            elif param_type == 'integer':
                min_val = param_config.get('min', 1)
                max_val = param_config.get('max', 100)
                parameters[param_name] = random.randint(min_val, max_val)
            
            elif param_type == 'date':
                parameters[param_name] = self._generate_date()
            
            elif param_type == 'choice':
                options = param_config.get('options', [])
                parameters[param_name] = random.choice(options) if options else ""
            
            elif param_type == 'error_type':
                parameters[param_name] = self._generate_error_type()
            
            elif param_type == 's3_bucket_name':
                parameters[param_name] = self._generate_s3_bucket_name()
            
            elif param_type == 'cidr_block':
                parameters[param_name] = self._generate_cidr_block()
            
            elif param_type == 'aws_az':
                parameters[param_name] = self._generate_aws_az()
            
            elif param_type == 'filename':
                extension = param_config.get('extension', 'txt')
                parameters[param_name] = self._generate_filename(extension)
            
            elif param_type == 'tags':
                count = param_config.get('count', 3)
                parameters[param_name] = self._generate_tags(count)
            
            else:
                parameters[param_name] = ""
        
        return parameters
    
    def generate_question_with_params(self, question: Question) -> Dict[str, Any]:
        """Generate a question instance with randomized parameters"""
        try:
            schema = json.loads(question.parameters_schema)
            parameters = self.generate_parameters(schema)
            
            # Substitute parameters in template
            generated_description = self._substitute_parameters(
                question.template, parameters
            )
            
            return {
                'id': question.id,
                'category': question.category,
                'title': question.title,
                'description': generated_description,
                'original_template': question.template,
                'parameters': parameters,
                'time_limit_minutes': question.time_limit_minutes,
                'difficulty': question.difficulty
            }
            
        except json.JSONDecodeError:
            # Fallback if schema is invalid
            return {
                'id': question.id,
                'category': question.category,
                'title': question.title,
                'description': question.description,
                'original_template': question.template,
                'parameters': {},
                'time_limit_minutes': question.time_limit_minutes,
                'difficulty': question.difficulty
            }
    
    def _substitute_parameters(self, template: str, parameters: Dict[str, Any]) -> str:
        """Substitute parameters in template string"""
        result = template
        
        # Handle special parameter formatting
        for key, value in parameters.items():
            if key == 'tags':
                # Format tags as key=value pairs
                tag_string = ", ".join([f"{k}={v}" for k, v in value.items()])
                result = result.replace(f'{{{key}}}', tag_string)
            else:
                result = result.replace(f'{{{key}}}', str(value))
        
        return result
    
    def _generate_csv_columns(self, count: int) -> str:
        """Generate CSV column names"""
        columns = ['product', 'region', 'sales', 'quantity', 'date', 'customer', 'category', 'price']
        selected = random.sample(columns, min(count, len(columns)))
        return ", ".join(selected)
    
    def _generate_region(self) -> str:
        """Generate a random region"""
        regions = ['North America', 'Europe', 'Asia Pacific', 'South America', 'Africa']
        return random.choice(regions)
    
    def _generate_date(self) -> str:
        """Generate a random date"""
        start_date = datetime.now() - timedelta(days=365)
        end_date = datetime.now()
        random_date = start_date + timedelta(
            seconds=random.randint(0, int((end_date - start_date).total_seconds()))
        )
        return random_date.strftime('%Y-%m-%d')
    
    def _generate_error_type(self) -> str:
        """Generate a random error type"""
        error_types = ['404', '500', 'Connection Timeout', 'Authentication Failed', 'Permission Denied']
        return random.choice(error_types)
    
    def _generate_s3_bucket_name(self) -> str:
        """Generate a random S3 bucket name"""
        prefix = random.choice(['my-app', 'project-data', 'backup-storage', 'logs-archive'])
        suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))
        return f"{prefix}-{suffix}"
    
    def _generate_cidr_block(self) -> str:
        """Generate a random CIDR block"""
        base = f"10.{random.randint(0, 255)}"
        mask = random.choice([16, 20, 24, 28])
        return f"{base}.0.0/{mask}"
    
    def _generate_aws_az(self) -> str:
        """Generate a random AWS availability zone"""
        azs = ['us-east-1a', 'us-east-1b', 'us-west-2a', 'eu-west-1a', 'ap-southeast-1a']
        return random.choice(azs)
    
    def _generate_filename(self, extension: str) -> str:
        """Generate a random filename"""
        prefixes = ['server', 'app', 'system', 'service', 'monitor']
        suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))
        return f"{random.choice(prefixes)}-{suffix}.{extension}"
    
    def _generate_tags(self, count: int) -> Dict[str, str]:
        """Generate random tags"""
        tag_keys = ['Environment', 'Team', 'Project', 'CostCenter', 'Owner']
        tag_values = ['dev', 'prod', 'staging', 'backend', 'frontend', 'data', 'infra']
        
        tags = {}
        for _ in range(count):
            key = random.choice(tag_keys)
            value = random.choice(tag_values)
            tags[key] = value
        
        return tags
    
    def get_question_by_id(self, question_id: int) -> Optional[Question]:
        """Get a specific question by ID"""
        return self.db.query(Question).filter(Question.id == question_id).first()
    
    def get_questions_by_category(self, category: str, limit: int = 10) -> List[Question]:
        """Get questions by category"""
        return self.db.query(Question).filter(
            Question.category == category,
            Question.is_active == True
        ).limit(limit).all()