"""
Model Training Script
Run this script once to train and save the ML model before launching the app.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def train():
    print("=" * 55)
    print("  AI Medical Symptom Checker — Model Trainer")
    print("=" * 55)

    from ml.model import get_checker

    csv_path = os.path.join(os.path.dirname(__file__), 'data', 'symptoms_dataset.csv')

    if not os.path.exists(csv_path):
        print(f"[ERROR] Dataset not found at: {csv_path}")
        sys.exit(1)

    checker = get_checker()
    print(f"\n[INFO] Using dataset: {csv_path}")

    try:
        result = checker.train(csv_path)
        print(f"\n✅ Training Complete!")
        print(f"   Accuracy     : {result['accuracy'] * 100:.2f}%")
        print(f"   Diseases     : {result['num_diseases']}")
        print(f"   TF-IDF Feats : {result['num_features']}")
        print(f"\n   Model saved to: models/")
        print("\n   You can now run:  python main.py")
    except Exception as e:
        print(f"\n[ERROR] Training failed: {e}")
        raise


if __name__ == '__main__':
    train()
