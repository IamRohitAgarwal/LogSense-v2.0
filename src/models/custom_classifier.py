import numpy as np
import pandas as pd
from typing import List, Dict, Tuple
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report, accuracy_score
import joblib
import os
from src.utils.logger import logger

class LogClassifier:
    """Custom classifier for log analysis and root cause identification"""
    
    def __init__(self):
        self.vectorizer = None
        self.category_encoder = None
        self.severity_encoder = None
        self.category_model = None
        self.severity_model = None
        self.is_trained = False
        
    def prepare_features(self, logs: List[str]) -> np.ndarray:
        """Prepare features from log messages"""
        if self.vectorizer is None:
            self.vectorizer = TfidfVectorizer(
                max_features=5000,
                ngram_range=(1, 2),
                stop_words='english',
                lowercase=True
            )
            features = self.vectorizer.fit_transform(logs)
        else:
            features = self.vectorizer.transform(logs)
            
        return features.toarray()
    
    def train(self, logs: List[str], labels: List[Dict]) -> None:
        """Train the classifier on log data"""
        try:
            logger.info("Starting model training...")
            
            # Prepare features
            X = self.prepare_features(logs)
            
            # Extract labels
            categories = [label['category'] for label in labels]
            severities = [label['severity'] for label in labels]
            
            # Encode labels
            self.category_encoder = LabelEncoder()
            self.severity_encoder = LabelEncoder()
            
            y_category = self.category_encoder.fit_transform(categories)
            y_severity = self.severity_encoder.fit_transform(severities)
            
            # Train category classifier
            self.category_model = RandomForestClassifier(
                n_estimators=100,
                random_state=42,
                max_depth=10,
                min_samples_split=5,
                min_samples_leaf=2
            )
            self.category_model.fit(X, y_category)
            
            # Train severity classifier
            self.severity_model = RandomForestClassifier(
                n_estimators=100,
                random_state=42,
                max_depth=8,
                min_samples_split=5,
                min_samples_leaf=2
            )
            self.severity_model.fit(X, y_severity)
            
            self.is_trained = True
            
            # Calculate training accuracy
            cat_pred = self.category_model.predict(X)
            sev_pred = self.severity_model.predict(X)
            
            cat_accuracy = accuracy_score(y_category, cat_pred)
            sev_accuracy = accuracy_score(y_severity, sev_pred)
            
            logger.info(f"Training completed. Category accuracy: {cat_accuracy:.3f}, Severity accuracy: {sev_accuracy:.3f}")
            
        except Exception as e:
            logger.error(f"Error during training: {e}")
            raise
    
    def predict(self, logs: List[str]) -> List[Dict]:
        """Predict category and severity for logs"""
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        try:
            # Prepare features
            X = self.prepare_features(logs)
            
            # Make predictions
            category_pred = self.category_model.predict(X)
            severity_pred = self.severity_model.predict(X)
            
            # Get prediction probabilities
            category_proba = self.category_model.predict_proba(X)
            severity_proba = self.severity_model.predict_proba(X)
            
            results = []
            for i, log in enumerate(logs):
                # Decode predictions
                category = self.category_encoder.inverse_transform([category_pred[i]])[0]
                severity = self.severity_encoder.inverse_transform([severity_pred[i]])[0]
                
                # Get confidence scores
                category_confidence = np.max(category_proba[i])
                severity_confidence = np.max(severity_proba[i])
                
                # Extract root cause and fixes
                root_cause = self._extract_root_cause(log, category)
                fixes = self._generate_fixes(category, severity)
                
                results.append({
                    'log': log,
                    'category': category,
                    'severity': severity,
                    'category_confidence': float(category_confidence),
                    'severity_confidence': float(severity_confidence),
                    'root_cause': root_cause,
                    'suggested_fixes': fixes
                })
            
            return results
            
        except Exception as e:
            logger.error(f"Error during prediction: {e}")
            raise
    
    def _extract_root_cause(self, log: str, category: str) -> str:
        """Extract root cause based on log content and category"""
        log_lower = log.lower()
        
        if category == "database":
            if "connection" in log_lower and "failed" in log_lower:
                return "Database connection failure"
            elif "timeout" in log_lower:
                return "Database query timeout"
            elif "permission" in log_lower:
                return "Database access permission issue"
            elif "deadlock" in log_lower:
                return "Database deadlock"
        elif category == "network":
            if "connection refused" in log_lower:
                return "Network connection refused"
            elif "timeout" in log_lower:
                return "Network timeout"
            elif "dns" in log_lower:
                return "DNS resolution failure"
            elif "unreachable" in log_lower:
                return "Host unreachable"
        elif category == "memory":
            if "outofmemory" in log_lower or "out of memory" in log_lower:
                return "Memory exhaustion"
            elif "heap" in log_lower:
                return "Heap memory issue"
            elif "gc" in log_lower:
                return "Garbage collection issue"
        elif category == "security":
            if "login" in log_lower and "failed" in log_lower:
                return "Authentication failure"
            elif "unauthorized" in log_lower:
                return "Access denied"
            elif "brute force" in log_lower:
                return "Brute force attack"
        elif category == "filesystem":
            if "permission denied" in log_lower:
                return "File permission issue"
            elif "disk" in log_lower and "full" in log_lower:
                return "Disk space exhausted"
            elif "not found" in log_lower:
                return "File not found"
        
        return f"Unknown {category} issue"
    
    def _generate_fixes(self, category: str, severity: str) -> List[str]:
        """Generate suggested fixes based on category and severity"""
        fix_templates = {
            "database": [
                "Check database server status and connectivity",
                "Verify database credentials and permissions",
                "Review database configuration settings",
                "Monitor database performance metrics",
                "Implement connection retry logic"
            ],
            "network": [
                "Verify network connectivity and routing",
                "Check firewall and security group settings",
                "Validate DNS configuration",
                "Test endpoint availability",
                "Implement circuit breaker pattern"
            ],
            "memory": [
                "Increase memory allocation if possible",
                "Optimize memory usage and garbage collection",
                "Check for memory leaks in the application",
                "Monitor memory usage patterns",
                "Consider memory profiling"
            ],
            "security": [
                "Verify user credentials and authentication",
                "Review access control policies",
                "Enable multi-factor authentication",
                "Monitor for suspicious activities",
                "Update security configurations"
            ],
            "filesystem": [
                "Check available disk space",
                "Verify file and directory permissions",
                "Validate file paths and existence",
                "Run filesystem integrity checks",
                "Implement proper error handling"
            ],
            "application": [
                "Review application logs for errors",
                "Check application configuration",
                "Verify dependencies and versions",
                "Monitor application performance",
                "Implement proper error handling"
            ]
        }
        
        base_fixes = fix_templates.get(category, ["Investigate the issue further"])
        
        # Add severity-specific fixes
        if severity in ["high", "critical"]:
            base_fixes.insert(0, "🚨 URGENT: Immediate attention required")
            base_fixes.append("Escalate to senior team if unresolved")
        
        return base_fixes
    
    def evaluate(self, test_logs: List[str], test_labels: List[Dict]) -> Dict:
        """Evaluate model performance on test data"""
        if not self.is_trained:
            raise ValueError("Model must be trained before evaluation")
        
        try:
            predictions = self.predict(test_logs)
            
            # Extract true labels
            true_categories = [label['category'] for label in test_labels]
            true_severities = [label['severity'] for label in test_labels]
            
            # Extract predicted labels
            pred_categories = [pred['category'] for pred in predictions]
            pred_severities = [pred['severity'] for pred in predictions]
            
            # Generate classification reports
            category_report = classification_report(true_categories, pred_categories, output_dict=True)
            severity_report = classification_report(true_severities, pred_severities, output_dict=True)
            
            return {
                'category_report': category_report,
                'severity_report': severity_report,
                'overall_accuracy': {
                    'category': category_report['accuracy'],
                    'severity': severity_report['accuracy']
                }
            }
            
        except Exception as e:
            logger.error(f"Error during evaluation: {e}")
            raise
    
    def save_model(self, model_dir: str) -> None:
        """Save trained models to disk"""
        if not self.is_trained:
            raise ValueError("Model must be trained before saving")
        
        try:
            os.makedirs(model_dir, exist_ok=True)
            
            # Save models
            joblib.dump(self.category_model, os.path.join(model_dir, 'category_model.pkl'))
            joblib.dump(self.severity_model, os.path.join(model_dir, 'severity_model.pkl'))
            joblib.dump(self.vectorizer, os.path.join(model_dir, 'vectorizer.pkl'))
            joblib.dump(self.category_encoder, os.path.join(model_dir, 'category_encoder.pkl'))
            joblib.dump(self.severity_encoder, os.path.join(model_dir, 'severity_encoder.pkl'))
            
            logger.info(f"Models saved to {model_dir}")
            
        except Exception as e:
            logger.error(f"Error saving models: {e}")
            raise
    
    def load_model(self, model_dir: str) -> None:
        """Load trained models from disk"""
        try:
            self.category_model = joblib.load(os.path.join(model_dir, 'category_model.pkl'))
            self.severity_model = joblib.load(os.path.join(model_dir, 'severity_model.pkl'))
            self.vectorizer = joblib.load(os.path.join(model_dir, 'vectorizer.pkl'))
            self.category_encoder = joblib.load(os.path.join(model_dir, 'category_encoder.pkl'))
            self.severity_encoder = joblib.load(os.path.join(model_dir, 'severity_encoder.pkl'))
            
            self.is_trained = True
            logger.info(f"Models loaded from {model_dir}")
            
        except Exception as e:
            logger.error(f"Error loading models: {e}")
            raise
