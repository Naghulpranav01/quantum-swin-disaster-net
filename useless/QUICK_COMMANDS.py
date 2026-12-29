#!/usr/bin/env python
"""
QUICK REFERENCE - Disaster Classifier Commands
Copy-paste ready commands for common tasks.
"""

QUICK_COMMANDS = {
    "SETUP": [
        "python -m venv .venv",
        ".venv\\Scripts\\activate  # Windows",
        "pip install -r requirements.txt",
    ],
    "QUICK_TEST": [
        "python data/utils/download_disaster_datasets.py --mode dummy --per-class 10",
        "python train.py --model cnn --epochs 5",
        "python view_results.py",
    ],
    "FULL_TEST": [
        "python data/utils/download_disaster_datasets.py --mode dummy --per-class 20",
        "python train_all_models.py --epochs 30",
        "python view_results.py",
    ],
    "DOWNLOAD_KAGGLE": [
        "# Place kaggle.json in data/ first",
        "python data/utils/download_disaster_datasets.py --per-class 50",
    ],
    "TRAIN_SINGLE": [
        "python train.py --model convex_quantum --epochs 150 --pca-dim 4",
        "python train.py --model cnn --epochs 100",
        "python train.py --model quantum --epochs 150",
        "python train.py --model svm --epochs 50",
        "python train.py --model hybrid --epochs 150",
    ],
    "TRAIN_ALL": [
        "python train_all_models.py --epochs 100",
        "python train_all_models.py --models cnn,convex_quantum --epochs 150",
    ],
    "VIEW_RESULTS": [
        "python view_results.py",
    ],
}

if __name__ == '__main__':
    print("╔" + "="*70 + "╗")
    print("║" + " "*15 + "DISASTER CLASSIFIER - QUICK REFERENCE" + " "*20 + "║")
    print("╚" + "="*70 + "╝\n")
    
    for category, commands in QUICK_COMMANDS.items():
        print(f"\n{'='*72}")
        print(f"  {category}")
        print(f"{'='*72}")
        for i, cmd in enumerate(commands, 1):
            if cmd.startswith("#"):
                print(f"  {cmd}")
            else:
                print(f"  {i}. {cmd}")
    
    print(f"\n{'='*72}")
    print("  DOCUMENTATION FILES")
    print(f"{'='*72}")
    print("  • README_NEW_FEATURES.md - Full feature overview")
    print("  • COMPLETE_SETUP.md - Detailed setup & usage guide")
    print("  • IMPLEMENTATION_SUMMARY.md - Technical implementation details")
    print("  • This file - Quick commands reference")
    
    print(f"\n{'='*72}\n")
