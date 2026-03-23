import json
import pandas as pd
from typing import List, Dict, Tuple
from src.preprocessing.log_parser import parse_log
from src.utils.logger import logger

class LogDataset:
    """Dataset class for collecting and preparing log data for training"""
    
    def __init__(self):
        self.logs = []
        self.labels = []  # root_cause, severity, category
        self.categories = ["database", "network", "memory", "security", "application", "filesystem"]
        self.severity_levels = ["low", "medium", "high", "critical"]
        
    def collect_training_data(self, log_files: List[str]) -> None:
        """Collect and parse logs from multiple files"""
        try:
            for file_path in log_files:
                logger.info(f"Processing file: {file_path}")
                with open(file_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith('#'):
                            # Extract label if present (format: log_data | label)
                            if '|' in line:
                                log_part, label_part = line.rsplit('|', 1)
                                log_data = log_part.strip()
                                label_data = json.loads(label_part.strip())
                            else:
                                log_data = line
                                label_data = self._auto_label(log_data)
                            
                            self.logs.append(log_data)
                            self.labels.append(label_data)
                            
            logger.info(f"Collected {len(self.logs)} log entries")
            
        except Exception as e:
            logger.error(f"Error collecting training data: {e}")
    
    def _auto_label(self, log: str) -> Dict:
        """Auto-label logs based on keywords (for initial dataset)"""
        log_lower = log.lower()
        
        # Determine category
        category = "application"  # default
        if any(keyword in log_lower for keyword in ["database", "connection", "sql", "postgres", "mysql"]):
            category = "database"
        elif any(keyword in log_lower for keyword in ["network", "connection refused", "timeout", "dns"]):
            category = "network"
        elif any(keyword in log_lower for keyword in ["memory", "outofmemory", "heap", "gc"]):
            category = "memory"
        elif any(keyword in log_lower for keyword in ["login", "authentication", "unauthorized", "security"]):
            category = "security"
        elif any(keyword in log_lower for keyword in ["file", "disk", "filesystem", "permission"]):
            category = "filesystem"
            
        # Determine severity
        severity = "medium"  # default
        if "critical" in log_lower or "fatal" in log_lower:
            severity = "critical"
        elif "error" in log_lower:
            severity = "high"
        elif "warning" in log_lower:
            severity = "medium"
        else:
            severity = "low"
            
        # Extract potential root cause
        root_cause = self._extract_root_cause(log_lower, category)
        
        return {
            "category": category,
            "severity": severity,
            "root_cause": root_cause,
            "suggested_fixes": self._generate_fixes(root_cause, category)
        }
    
    def _extract_root_cause(self, log: str, category: str) -> str:
        """Extract root cause from log message"""
        if category == "database":
            if "connection" in log and "failed" in log:
                return "Database connection failure"
            elif "timeout" in log:
                return "Database query timeout"
            elif "permission" in log:
                return "Database access permission issue"
        elif category == "network":
            if "connection refused" in log:
                return "Network connection refused"
            elif "timeout" in log:
                return "Network timeout"
            elif "dns" in log:
                return "DNS resolution failure"
        elif category == "memory":
            if "outofmemory" in log:
                return "Memory exhaustion"
            elif "heap" in log:
                return "Heap memory issue"
            elif "gc" in log:
                return "Garbage collection issue"
        
        return "Unknown issue"
    
    def _generate_fixes(self, root_cause: str, category: str) -> List[str]:
        """Generate suggested fixes for common issues"""
        fix_templates = {
            "database": [
                "Check database server status",
                "Verify connection credentials",
                "Review network connectivity to database",
                "Check database configuration"
            ],
            "network": [
                "Verify network connectivity",
                "Check firewall settings",
                "Validate DNS configuration",
                "Test endpoint availability"
            ],
            "memory": [
                "Increase memory allocation",
                "Optimize memory usage",
                "Check for memory leaks",
                "Restart application"
            ],
            "security": [
                "Verify user credentials",
                "Check authentication system",
                "Review access permissions",
                "Enable multi-factor authentication"
            ],
            "filesystem": [
                "Check disk space",
                "Verify file permissions",
                "Check filesystem integrity",
                "Review file paths"
            ]
        }
        
        return fix_templates.get(category, ["Investigate the issue further"])
    
    def preprocess(self) -> Tuple[List[str], List[Dict]]:
        """Preprocess logs and labels for training"""
        processed_logs = []
        processed_labels = []
        
        for log, label in zip(self.logs, self.labels):
            # Parse log structure
            parsed_log = parse_log(log)
            processed_logs.append(f"{parsed_log['level']}: {parsed_log['message']}")
            
            # Convert labels to training format
            processed_labels.append({
                'category': self.categories.index(label['category']),
                'severity': self.severity_levels.index(label['severity']),
                'root_cause': label['root_cause'],
                'fixes': label['suggested_fixes']
            })
        
        return processed_logs, processed_labels
    
    def split_data(self, test_size: float = 0.2) -> Tuple:
        """Split dataset into training and testing sets"""
        from sklearn.model_selection import train_test_split
        
        X_train, X_test, y_train, y_test = train_test_split(
            self.logs, self.labels, test_size=test_size, random_state=42
        )
        
        return X_train, X_test, y_train, y_test
    
    def save_dataset(self, file_path: str) -> None:
        """Save dataset to file"""
        try:
            dataset = {
                'logs': self.logs,
                'labels': self.labels,
                'categories': self.categories,
                'severity_levels': self.severity_levels
            }
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(dataset, f, indent=2, ensure_ascii=False)
                
            logger.info(f"Dataset saved to {file_path}")
            
        except Exception as e:
            logger.error(f"Error saving dataset: {e}")
    
    def load_dataset(self, file_path: str) -> None:
        """Load dataset from file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                dataset = json.load(f)
                
            self.logs = dataset['logs']
            self.labels = dataset['labels']
            self.categories = dataset.get('categories', self.categories)
            self.severity_levels = dataset.get('severity_levels', self.severity_levels)
            
            logger.info(f"Dataset loaded from {file_path}")
            
        except Exception as e:
            logger.error(f"Error loading dataset: {e}")
