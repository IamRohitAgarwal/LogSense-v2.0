from groq import Groq
from src.config.settings import settings
from src.models.custom_classifier import LogClassifier
from src.training.trainer import ModelTrainer
import os
from typing import List, Dict, Optional

class LogAnalyzer:
    """Enhanced log analyzer with both AI and custom model support"""

    def __init__(self, use_custom_model: bool = False, model_path: str = None):
        self.use_custom_model = use_custom_model
        self.model_path = model_path
        
        # Initialize Groq client
        try:
            self.groq_client = Groq(api_key=settings.GROQ_API_KEY)
            self.use_groq = True
        except Exception as e:
            print(f"Groq client initialization failed: {e}")
            self.use_groq = False
        
        # Initialize custom model
        if self.use_custom_model and self.model_path:
            try:
                self.custom_model = LogClassifier()
                self.custom_model.load_model(self.model_path)
                print(f"Custom model loaded from {self.model_path}")
            except Exception as e:
                print(f"Failed to load custom model: {e}")
                self.use_custom_model = False
                self.custom_model = None
        else:
            self.custom_model = None

    def analyze(self, logs: List[str]) -> str:
        """Analyze logs using either Groq AI or custom trained model"""
        
        if self.use_custom_model and self.custom_model:
            return self._analyze_with_custom_model(logs)
        elif self.use_groq:
            return self._analyze_with_groq(logs)
        else:
            return self._mock_analysis(logs)

    def _analyze_with_custom_model(self, logs: List[str]) -> str:
        """Analyze logs using the trained custom model"""
        try:
            predictions = self.custom_model.predict(logs)
            
            # Format results similar to Groq output
            analysis = "## Custom Model Analysis\n\n"
            
            # Group by category for better organization
            categories = {}
            for pred in predictions:
                category = pred['category']
                if category not in categories:
                    categories[category] = []
                categories[category].append(pred)
            
            # Generate analysis for each category
            for category, preds in categories.items():
                analysis += f"### {category.upper()} ISSUES ({len(preds)} occurrences)\n\n"
                
                # Find most common root cause
                root_causes = [pred['root_cause'] for pred in preds]
                most_common = max(set(root_causes), key=root_causes.count)
                
                analysis += f"**Root Cause:** {most_common}\n\n"
                analysis += "**Possible Reasons:**\n"
                for pred in preds[:3]:  # Show top 3
                    confidence = pred.get('category_confidence', 0) * 100
                    analysis += f"- {pred['root_cause']} (confidence: {confidence:.1f}%)\n"
                
                analysis += "\n**Suggested Fixes:**\n"
                fixes = preds[0]['suggested_fixes']  # Use fixes from first prediction
                for i, fix in enumerate(fixes[:5], 1):
                    analysis += f"{i}. {fix}\n"
                
                analysis += "\n"
            
            # Add confidence summary
            avg_confidence = sum(pred.get('category_confidence', 0) for pred in predictions) / len(predictions)
            analysis += f"**Overall Model Confidence:** {avg_confidence * 100:.1f}%\n\n"
            analysis += "*Analysis powered by custom trained model*\n"
            
            return analysis
            
        except Exception as e:
            print(f"Custom model analysis failed: {e}")
            return self._analyze_with_groq(logs) if self.use_groq else self._mock_analysis(logs)

    def _analyze_with_groq(self, logs: List[str]) -> str:
        """Analyze logs using Groq AI"""
        try:
            prompt = f"""
            Analyze the following system logs and identify the root cause.

            Logs:
            {logs}

            Provide:
            1. Root cause
            2. Possible reasons
            3. Suggested fixes
            """

            response = self.groq_client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": prompt}]
            )

            return response.choices[0].message.content
            
        except Exception as e:
            print(f"Groq API call failed: {e}")
            return self._mock_analysis(logs)

    def _mock_analysis(self, logs: List[str]) -> str:
        """Fallback mock analysis"""
        return f"""
        Mock Analysis for logs: {logs}
        
        1. Root cause: Database connectivity issues detected
        2. Possible reasons: 
           - Database server is down
           - Network connectivity problems
           - Incorrect database credentials
        3. Suggested fixes:
           - Check database server status
           - Verify network connection
           - Review database configuration
        """

    def train_custom_model(self, dataset_path: Optional[str] = None, model_name: str = "logsense_classifier") -> Dict:
        """Train a custom model for log analysis"""
        try:
            trainer = ModelTrainer()
            results = trainer.train_pipeline(dataset_path=dataset_path, model_name=model_name)
            
            # Load the newly trained model
            self.model_path = os.path.join("models", model_name)
            self.custom_model = LogClassifier()
            self.custom_model.load_model(self.model_path)
            self.use_custom_model = True
            
            print(f"Custom model trained and loaded successfully!")
            print(f"Category accuracy: {results['evaluation']['overall_accuracy']['category']:.3f}")
            print(f"Severity accuracy: {results['evaluation']['overall_accuracy']['severity']:.3f}")
            
            return results
            
        except Exception as e:
            print(f"Model training failed: {e}")
            return {'error': str(e)}

    def switch_to_groq(self) -> None:
        """Switch to Groq AI for analysis"""
        self.use_custom_model = False
        print("Switched to Groq AI analysis")

    def switch_to_custom_model(self, model_path: str = None) -> None:
        """Switch to custom trained model"""
        if model_path:
            self.model_path = model_path
        
        if self.model_path and os.path.exists(self.model_path):
            try:
                if not self.custom_model:
                    self.custom_model = LogClassifier()
                self.custom_model.load_model(self.model_path)
                self.use_custom_model = True
                print(f"Switched to custom model: {self.model_path}")
            except Exception as e:
                print(f"Failed to load custom model: {e}")
        else:
            print("No custom model available")

    def get_model_info(self) -> Dict:
        """Get information about current analysis model"""
        if self.use_custom_model and self.custom_model:
            return {
                'type': 'custom',
                'path': self.model_path,
                'status': 'loaded' if self.custom_model.is_trained else 'not_trained'
            }
        elif self.use_groq:
            return {
                'type': 'groq',
                'model': 'llama-3.3-70b-versatile',
                'status': 'available'
            }
        else:
            return {
                'type': 'mock',
                'status': 'fallback_only'
            }