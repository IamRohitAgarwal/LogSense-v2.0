import os
import json
from typing import List, Dict, Optional
from src.data.dataset import LogDataset
from src.models.custom_classifier import LogClassifier
from src.utils.logger import logger
import pandas as pd

class ModelTrainer:
    """Training pipeline for LogSense models"""
    
    def __init__(self, data_dir: str = "data", models_dir: str = "models"):
        self.data_dir = data_dir
        self.models_dir = models_dir
        self.dataset = LogDataset()
        self.classifier = LogClassifier()
        
        # Create directories
        os.makedirs(self.data_dir, exist_ok=True)
        os.makedirs(self.models_dir, exist_ok=True)
    
    def create_sample_dataset(self) -> None:
        """Create a sample dataset for demonstration"""
        logger.info("Creating sample dataset...")
        
        sample_logs = [
            # Database issues
            "ERROR: Database connection failed to postgresql://localhost:5432/myapp",
            "WARNING: Connection timeout after 30 seconds",
            "ERROR: Connection refused - database server may be down",
            "FATAL: Unable to establish database connection",
            
            # Network issues
            "ERROR: Connection refused to api.external-service.com:443",
            "WARNING: Network latency spike detected - 1200ms",
            "ERROR: DNS resolution failed for api.external-service.com",
            "WARNING: Circuit breaker activated - service unavailable",
            
            # Memory issues
            "WARNING: High memory usage detected - 87% of 8GB used",
            "ERROR: OutOfMemoryError in thread main",
            "INFO: Garbage collection initiated",
            "FATAL: Application became unresponsive",
            
            # Security issues
            "WARNING: Failed login attempt for user 'admin' from IP 192.168.1.50",
            "ERROR: Authentication token expired",
            "WARNING: Multiple failed login attempts - possible brute force attack",
            "ERROR: Access denied for user 'john.doe' to resource '/admin/users'",
            
            # Filesystem issues
            "ERROR: File not found: /var/log/application.log",
            "WARNING: Disk space low - only 5% remaining on /dev/sda1",
            "ERROR: Permission denied when accessing /etc/config/app.properties",
            "WARNING: I/O operation failed - disk may be corrupted",
            
            # Application issues
            "ERROR: NullPointerException at com.example.service.UserService.getUser(UserService.java:245)",
            "FATAL: Application terminated unexpectedly",
            "ERROR: StackOverflowError in recursive function",
            "WARNING: Memory leak detected in cache manager"
        ]
        
        # Create labeled data
        for log in sample_logs:
            label = self.dataset._auto_label(log)
            self.dataset.logs.append(log)
            self.dataset.labels.append(label)
        
        # Save dataset
        dataset_path = os.path.join(self.data_dir, "sample_logs_dataset.json")
        self.dataset.save_dataset(dataset_path)
        logger.info(f"Sample dataset created with {len(self.dataset.logs)} entries")
    
    def load_dataset(self, dataset_path: str) -> None:
        """Load dataset from file"""
        self.dataset.load_dataset(dataset_path)
        logger.info(f"Loaded dataset with {len(self.dataset.logs)} entries")
    
    def prepare_training_data(self, test_size: float = 0.2) -> tuple:
        """Prepare training and testing data"""
        # Preprocess data
        processed_logs, processed_labels = self.dataset.preprocess()
        
        # Split data
        X_train, X_test, y_train, y_test = self.dataset.split_data(test_size)
        
        logger.info(f"Training data: {len(X_train)} entries")
        logger.info(f"Testing data: {len(X_test)} entries")
        
        return X_train, X_test, y_train, y_test
    
    def train_model(self, X_train: List[str], y_train: List[Dict]) -> None:
        """Train the classification model"""
        logger.info("Starting model training...")
        self.classifier.train(X_train, y_train)
    
    def evaluate_model(self, X_test: List[str], y_test: List[Dict]) -> Dict:
        """Evaluate the trained model"""
        logger.info("Evaluating model performance...")
        return self.classifier.evaluate(X_test, y_test)
    
    def save_model(self, model_name: str = "logsense_classifier") -> None:
        """Save the trained model"""
        model_path = os.path.join(self.models_dir, model_name)
        self.classifier.save_model(model_path)
        logger.info(f"Model saved as {model_name}")
    
    def load_model(self, model_name: str = "logsense_classifier") -> None:
        """Load a trained model"""
        model_path = os.path.join(self.models_dir, model_name)
        self.classifier.load_model(model_path)
        logger.info(f"Model loaded: {model_name}")
    
    def train_pipeline(self, dataset_path: Optional[str] = None, test_size: float = 0.2, 
                    save_model: bool = True, model_name: str = "logsense_classifier") -> Dict:
        """Complete training pipeline"""
        try:
            # Step 1: Load or create dataset
            if dataset_path and os.path.exists(dataset_path):
                self.load_dataset(dataset_path)
            else:
                logger.info("No dataset provided, creating sample dataset...")
                self.create_sample_dataset()
                dataset_path = os.path.join(self.data_dir, "sample_logs_dataset.json")
                self.load_dataset(dataset_path)
            
            # Step 2: Prepare training data
            X_train, X_test, y_train, y_test = self.prepare_training_data(test_size)
            
            # Step 3: Train model
            self.train_model(X_train, y_train)
            
            # Step 4: Evaluate model
            evaluation_results = self.evaluate_model(X_test, y_test)
            
            # Step 5: Save model
            if save_model:
                self.save_model(model_name)
            
            # Log results
            logger.info("Training pipeline completed successfully!")
            logger.info(f"Category accuracy: {evaluation_results['overall_accuracy']['category']:.3f}")
            logger.info(f"Severity accuracy: {evaluation_results['overall_accuracy']['severity']:.3f}")
            
            return {
                'training_samples': len(X_train),
                'testing_samples': len(X_test),
                'evaluation': evaluation_results,
                'model_path': os.path.join(self.models_dir, model_name) if save_model else None
            }
            
        except Exception as e:
            logger.error(f"Training pipeline failed: {e}")
            raise
    
    def predict_logs(self, logs: List[str]) -> List[Dict]:
        """Make predictions on new logs"""
        if not self.classifier.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        return self.classifier.predict(logs)
    
    def generate_training_report(self, evaluation_results: Dict, output_path: str) -> None:
        """Generate a detailed training report"""
        try:
            report = {
                'model_performance': {
                    'category_accuracy': evaluation_results['overall_accuracy']['category'],
                    'severity_accuracy': evaluation_results['overall_accuracy']['severity']
                },
                'category_classification_report': evaluation_results['category_report'],
                'severity_classification_report': evaluation_results['severity_report'],
                'recommendations': self._generate_recommendations(evaluation_results)
            }
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Training report saved to {output_path}")
            
        except Exception as e:
            logger.error(f"Error generating report: {e}")
    
    def _generate_recommendations(self, evaluation_results: Dict) -> List[str]:
        """Generate recommendations based on model performance"""
        recommendations = []
        
        cat_accuracy = evaluation_results['overall_accuracy']['category']
        sev_accuracy = evaluation_results['overall_accuracy']['severity']
        
        if cat_accuracy < 0.8:
            recommendations.append("Category accuracy is below 80%. Consider collecting more training data.")
            recommendations.append("Review category labels for consistency and accuracy.")
        
        if sev_accuracy < 0.85:
            recommendations.append("Severity accuracy is below 85%. Review severity labeling criteria.")
        
        if cat_accuracy > 0.95 and sev_accuracy > 0.95:
            recommendations.append("Excellent model performance! Ready for production deployment.")
        
        # Check for class imbalance
        cat_report = evaluation_results['category_report']
        for class_name, metrics in cat_report.items():
            if isinstance(metrics, dict) and metrics.get('support', 0) < 10:
                recommendations.append(f"Class '{class_name}' has low support. Consider collecting more samples.")
        
        return recommendations

# Utility function for easy training
def train_logsense_model(dataset_path: str = None, model_name: str = "logsense_classifier") -> Dict:
    """Convenience function to train LogSense model"""
    trainer = ModelTrainer()
    return trainer.train_pipeline(dataset_path=dataset_path, model_name=model_name)

# Utility function for prediction
def predict_with_model(logs: List[str], model_name: str = "logsense_classifier") -> List[Dict]:
    """Convenience function to make predictions"""
    trainer = ModelTrainer()
    trainer.load_model(model_name)
    return trainer.predict_logs(logs)
