#!/usr/bin/env python3
"""
LogSense Model Training Script

This script provides an easy way to train custom models for log analysis.
Run this script to train a model on your own log data or use the sample dataset.
"""

import os
import sys
import argparse
from src.training.trainer import train_logsense_model
from src.utils.logger import logger

def main():
    parser = argparse.ArgumentParser(description='Train LogSense Custom Model')
    parser.add_argument('--dataset', type=str, help='Path to custom dataset file (optional)')
    parser.add_argument('--model-name', type=str, default='logsense_classifier', 
                       help='Name for the trained model (default: logsense_classifier)')
    parser.add_argument('--test-size', type=float, default=0.2, 
                       help='Test set proportion (default: 0.2)')
    parser.add_argument('--create-sample', action='store_true', 
                       help='Create and train on sample dataset')
    
    args = parser.parse_args()
    
    print("🤖 LogSense Model Training")
    print("=" * 50)
    
    try:
        if args.create_sample or not args.dataset:
            print("📝 Creating sample dataset...")
            dataset_path = None
        else:
            print(f"📂 Using dataset: {args.dataset}")
            dataset_path = args.dataset
        
        print(f"🎯 Model name: {args.model_name}")
        print(f"📊 Test split: {args.test_size}")
        print("\n🚀 Starting training...")
        
        # Train the model
        results = train_logsense_model(
            dataset_path=dataset_path,
            model_name=args.model_name
        )
        
        if 'error' in results:
            print(f"❌ Training failed: {results['error']}")
            return 1
        
        # Display results
        print("\n✅ Training completed successfully!")
        print("=" * 50)
        print(f"📊 Training samples: {results['training_samples']}")
        print(f"🧪 Testing samples: {results['testing_samples']}")
        print(f"💾 Model saved to: {results['model_path']}")
        
        if 'evaluation' in results:
            eval_results = results['evaluation']
            print(f"\n📈 Model Performance:")
            print(f"   Category Accuracy: {eval_results['overall_accuracy']['category']:.3f}")
            print(f"   Severity Accuracy: {eval_results['overall_accuracy']['severity']:.3f}")
        
        print("\n🎉 Your custom model is ready to use!")
        print("💡 You can now switch to the custom model in the Streamlit app.")
        
        return 0
        
    except KeyboardInterrupt:
        print("\n⚠️ Training interrupted by user")
        return 1
    except Exception as e:
        print(f"\n❌ Training failed with error: {e}")
        logger.error(f"Training error: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
