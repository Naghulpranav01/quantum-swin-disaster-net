#!/usr/bin/env python
"""
Train All Disaster Classifier Models
Trains CNN, Quantum, SVM, Hybrid, and Convex Quantum models in sequence.
Saves metrics and visualizations for each model.
"""

import os
import sys
import argparse
import json
from pathlib import Path

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src import config
from src.dataset import build_dataloaders


def run_training(model_name: str, epochs: int, pca_dim: int = 4):
    """Run training for a specific model."""
    cmd = f"python train.py --model {model_name} --epochs {epochs} --pca-dim {pca_dim}"
    print(f"\n{'='*70}")
    print(f"Training: {model_name.upper()}")
    print(f"{'='*70}")
    return os.system(cmd)


def organize_results():
    """Organize results directory structure."""
    results_dir = Path(config.RESULTS_DIR)
    
    # Create subdirectories
    (results_dir / 'figures').mkdir(parents=True, exist_ok=True)
    (results_dir / 'checkpoints').mkdir(parents=True, exist_ok=True)
    (results_dir / 'metrics').mkdir(parents=True, exist_ok=True)
    
    # Move PNG files to figures
    for png_file in results_dir.glob('*.png'):
        new_path = results_dir / 'figures' / png_file.name
        if not new_path.exists():
            png_file.rename(new_path)
    
    # Move JSON metrics
    for json_file in results_dir.glob('*_metrics.json'):
        new_path = results_dir / 'metrics' / json_file.name
        json_file.rename(new_path)
    
    print(f"\n✓ Results organized in: {results_dir}")
    print(f"  - figures/: PNG confusion matrices and plots")
    print(f"  - checkpoints/: Model weights (.pth)")
    print(f"  - metrics/: JSON metric files")


def generate_summary_report():
    """Generate a summary report of all trained models."""
    metrics_dir = Path(config.RESULTS_DIR)
    
    print(f"\n{'='*70}")
    print("TRAINING SUMMARY")
    print(f"{'='*70}\n")
    
    models = ['cnn', 'quantum', 'svm', 'hybrid', 'convex_quantum']
    results = {}
    
    for model in models:
        metrics_file = metrics_dir / f'{model}_metrics.json'
        if metrics_file.exists():
            try:
                with open(metrics_file, 'r') as f:
                    metrics = json.load(f)
                    results[model] = metrics
                    accuracy = metrics.get('accuracy', 0) * 100
                    f1 = metrics.get('macro_f1', 0)
                    print(f"✓ {model:15} Acc: {accuracy:6.2f}%  F1: {f1:.4f}")
            except:
                print(f"✗ {model:15} Failed to load metrics")
        else:
            print(f"⚠ {model:15} Metrics not found")
    
    # Find best model
    if results:
        best_model = max(results.items(), 
                        key=lambda x: x[1].get('macro_f1', 0))[0]
        print(f"\n🏆 Best F1-Score: {best_model.upper()}")
        
        best_acc = max(results.items(),
                      key=lambda x: x[1].get('accuracy', 0))[0]
        print(f"🥇 Best Accuracy: {best_acc.upper()}")
    
    print(f"\n{'='*70}")


def main():
    parser = argparse.ArgumentParser(
        description='Train all Disaster Classifier models'
    )
    parser.add_argument('--epochs', type=int, default=100,
                       help='Number of epochs for training')
    parser.add_argument('--models', type=str, default='all',
                       help='Comma-separated list of models or "all"')
    parser.add_argument('--pca-dim', type=int, default=4,
                       help='PCA dimension for quantum models')
    parser.add_argument('--skip-view', action='store_true',
                       help='Skip viewing results at the end')
    
    args = parser.parse_args()
    
    # Ensure data directory exists
    Path(config.DATA_DIR).mkdir(parents=True, exist_ok=True)
    Path(config.RESULTS_DIR).mkdir(parents=True, exist_ok=True)
    Path(config.FIGURES_DIR).mkdir(parents=True, exist_ok=True)
    
    print("\n" + "╔" + "="*68 + "╗")
    print("║" + " "*12 + "DISASTER CLASSIFIER - TRAINING ALL MODELS" + " "*14 + "║")
    print("╚" + "="*68 + "╝\n")
    
    # Determine which models to train
    if args.models.lower() == 'all':
        models = ['cnn', 'quantum', 'svm', 'hybrid', 'convex_quantum']
    else:
        models = [m.strip().lower() for m in args.models.split(',')]
    
    print(f"Models to train: {', '.join(m.upper() for m in models)}")
    print(f"Epochs: {args.epochs}")
    print(f"Data directory: {config.DATA_DIR}")
    print(f"Results directory: {config.RESULTS_DIR}\n")
    
    # Check if data exists
    if not any(Path(config.DATA_DIR).glob('*/*')):
        print("⚠️  No data found in data/processed/")
        print("   Run: python data/utils/download_disaster_datasets.py --mode dummy")
        response = input("   Continue anyway? (y/n): ")
        if response.lower() != 'y':
            sys.exit(1)
    
    # Train models
    failed_models = []
    for model in models:
        try:
            result = run_training(model, args.epochs, args.pca_dim)
            if result != 0:
                failed_models.append(model)
        except Exception as e:
            print(f"✗ Error training {model}: {e}")
            failed_models.append(model)
    
    # Organize results
    print(f"\n{'='*70}")
    print("Organizing Results...")
    print(f"{'='*70}")
    organize_results()
    
    # Generate summary
    generate_summary_report()
    
    # View results if requested
    if not args.skip_view:
        print(f"\n{'='*70}")
        print("Opening Results Viewer...")
        print(f"{'='*70}")
        os.system("python view_results.py")
    
    # Print summary
    if failed_models:
        print(f"\n⚠️  Failed models: {', '.join(failed_models)}")
    else:
        print(f"\n✅ All models trained successfully!")
    
    print(f"\n📁 Results saved to: {Path(config.RESULTS_DIR).absolute()}")


if __name__ == '__main__':
    main()
