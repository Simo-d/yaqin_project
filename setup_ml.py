#!/usr/bin/env python
"""
Setup ML models for better analysis accuracy.
"""
import subprocess
import sys

def install_ml_packages():
    """Install ML packages for better accuracy."""
    packages = [
        'transformers',
        'torch',
        'scikit-learn',
        'numpy'
    ]
    
    print("🚀 Installing ML packages for better accuracy...")
    print("This may take a few minutes on first run.\n")
    
    for package in packages:
        print(f"Installing {package}...")
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
            print(f"✅ {package} installed successfully!")
        except subprocess.CalledProcessError:
            print(f"⚠️ Warning: Could not install {package}")
    
    print("\n✅ ML packages installation complete!")
    print("The first analysis may take longer as models download.\n")
    
    # Test import
    try:
        import transformers
        import torch
        print("✅ ML libraries are working!")
        print(f"Transformers version: {transformers.__version__}")
        print(f"PyTorch version: {torch.__version__}")
        
        # Pre-download a model for faster first run
        print("\n📥 Pre-downloading fake news detection model...")
        from transformers import pipeline
        try:
            model = pipeline("text-classification", 
                           model="hamzab/roberta-fake-news-classification",
                           device=-1)
            print("✅ Model downloaded successfully!")
        except:
            print("⚠️ Could not pre-download model. It will download on first use.")
            
    except ImportError as e:
        print(f"⚠️ Warning: {e}")
        print("Analysis will use rule-based detection.")

if __name__ == "__main__":
    install_ml_packages()
