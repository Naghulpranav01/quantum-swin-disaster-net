"""
Smart Kaggle Dataset Manager for disaster-damage-5class dataset.

Downloads samples efficiently without requiring full dataset download.

Usage:
    # Download 30 samples per class (fast iteration)
    python data/utils/kaggle_dataset_manager.py --per-class 30 --mode sample
    
    # Download 200 samples per class (training)
    python data/utils/kaggle_dataset_manager.py --per-class 200 --mode full
    
    # Create dummy data for testing (no Kaggle needed)
    python data/utils/kaggle_dataset_manager.py --mode dummy --num-per-class 5
"""

import argparse
import os
import sys
from pathlib import Path
from typing import Dict, List
import json
import shutil
import random


def setup_kaggle_credentials():
    """Ensure kaggle.json exists and is accessible."""
    kaggle_json = Path(__file__).parent.parent / 'kaggle.json'
    if kaggle_json.exists():
        os.environ['KAGGLE_CONFIG_DIR'] = str(kaggle_json.parent)
        print(f"✓ Using Kaggle credentials from {kaggle_json}")
        return True
    
    home_kaggle = Path.home() / '.kaggle' / 'kaggle.json'
    if home_kaggle.exists():
        os.environ['KAGGLE_CONFIG_DIR'] = str(home_kaggle.parent)
        print(f"✓ Using Kaggle credentials from {home_kaggle}")
        return True
    
    print("✗ kaggle.json not found. Place it in data/ directory or ~/.kaggle/")
    return False


def download_samples(dataset_slug: str, per_class: int, dest: str = 'data/raw'):
    """
    Download N files per class from Kaggle dataset.
    Organizes into class folders.
    """
    # Make paths absolute if relative
    if not os.path.isabs(dest):
        dest = os.path.join(os.path.dirname(__file__), '..', '..', dest)
    
    try:
        from kaggle.api.kaggle_api_extended import KaggleApi
    except ImportError:
        print("✗ kaggle package not found. Install: pip install kaggle")
        return False
    
    if not setup_kaggle_credentials():
        return False
    
    api = KaggleApi()
    try:
        api.authenticate()
        print("✓ Authenticated with Kaggle")
    except Exception as e:
        print(f"✗ Kaggle authentication failed: {e}")
        return False
    
    dest_path = Path(dest).resolve()
    dest_path.mkdir(parents=True, exist_ok=True)
    
    try:
        # List all files in dataset
        files_obj = api.dataset_list_files(dataset_slug)
        all_files = files_obj.files
        print(f"✓ Found {len(all_files)} files in dataset")
        
        # Group files by class (assumes structure: class_name/file_name)
        classes: Dict[str, List[str]] = {}
        for f in all_files:
            parts = f.name.split('/')
            if len(parts) >= 2:
                class_name = parts[0]
                file_path = f.name
                if class_name not in classes:
                    classes[class_name] = []
                classes[class_name].append(file_path)
        
        print(f"✓ Identified {len(classes)} classes: {list(classes.keys())}")
        
        # Download N samples per class
        total_downloaded = 0
        for class_name, files in classes.items():
            class_dest = dest_path / class_name
            class_dest.mkdir(parents=True, exist_ok=True)
            
            # Sample files (but prioritize if already present)
            sample_files = files[:per_class]
            print(f"\n  [{class_name}] Downloading {len(sample_files)} files...")
            
            for i, file_path in enumerate(sample_files, 1):
                try:
                    # Extract just filename
                    filename = Path(file_path).name
                    target_path = class_dest / filename
                    
                    if target_path.exists():
                        print(f"    [{i}/{len(sample_files)}] {filename} (already exists)")
                    else:
                        api.dataset_download_file(dataset_slug, file_path, 
                                                 path=str(class_dest), quiet=True)
                        print(f"    [{i}/{len(sample_files)}] ✓ {filename}")
                        total_downloaded += 1
                except Exception as e:
                    print(f"    [{i}/{len(sample_files)}] ✗ {filename}: {e}")
        
        print(f"\n✓ Downloaded {total_downloaded} files to {dest_path}")
        return True
        
    except Exception as e:
        print(f"✗ Error downloading: {e}")
        return False


def create_dummy_data(num_per_class: int = 5, dest: str = 'data/raw'):
    """
    Create dummy image data for testing without Kaggle.
    Generates random RGB images for each class.
    """
    import numpy as np
    from PIL import Image
    
    # Make paths absolute if relative
    if not os.path.isabs(dest):
        dest = os.path.join(os.path.dirname(__file__), '..', '..', dest)
    
    classes = ['flood', 'fire', 'earthquake', 'cyclone', 'landslide', 'normal']
    dest_path = Path(dest).resolve()
    
    # Ensure directory exists
    if not dest_path.exists():
        dest_path.mkdir(parents=True, exist_ok=True)
    
    print(f"Creating dummy dataset with {num_per_class} samples per class...")
    print(f"Destination: {dest_path}")
    
    for class_name in classes:
        class_dir = dest_path / class_name
        if not class_dir.exists():
            class_dir.mkdir(parents=True, exist_ok=True)
        
        for i in range(num_per_class):
            # Create random RGB image
            img_array = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
            img = Image.fromarray(img_array, 'RGB')
            
            img_path = class_dir / f"dummy_{i:04d}.jpg"
            img.save(img_path)
        
        print(f"  ✓ {class_name}: {num_per_class} dummy images")
    
    print(f"✓ Dummy dataset created at {dest_path}")
    return True


def prepare_processed_dataset(raw_dir: str = 'data/raw', 
                            processed_dir: str = 'data/processed'):
    """Copy from raw to processed directory for training."""
    # Make paths absolute if relative
    if not os.path.isabs(raw_dir):
        raw_dir = os.path.join(os.path.dirname(__file__), '..', '..', raw_dir)
    if not os.path.isabs(processed_dir):
        processed_dir = os.path.join(os.path.dirname(__file__), '..', '..', processed_dir)
    
    raw_path = Path(raw_dir)
    processed_path = Path(processed_dir)
    
    if not raw_path.exists():
        print(f"✗ Raw data not found at {raw_path}")
        return False
    
    processed_path.mkdir(parents=True, exist_ok=True)
    
    # Copy class directories
    for class_dir in raw_path.iterdir():
        if class_dir.is_dir():
            dest_class = processed_path / class_dir.name
            if dest_class.exists():
                shutil.rmtree(dest_class)
            shutil.copytree(class_dir, dest_class)
            file_count = len(list(dest_class.glob('*')))
            print(f"  ✓ {class_dir.name}: {file_count} files")
    
    print(f"✓ Data prepared at {processed_path}")
    return True


def main():
    parser = argparse.ArgumentParser(
        description='Download disaster-damage-5class dataset from Kaggle'
    )
    parser.add_argument('--mode', choices=['sample', 'full', 'dummy'], 
                       default='sample',
                       help='Download mode: sample (quick), full (complete), dummy (no API)')
    parser.add_argument('--per-class', type=int, default=30,
                       help='Images per class to download (for sample/full mode)')
    parser.add_argument('--num-per-class', type=int, default=5,
                       help='Dummy images per class (for dummy mode)')
    parser.add_argument('--dataset', default='sarthaktandulje/disaster-damage-5class',
                       help='Kaggle dataset slug')
    parser.add_argument('--raw-dir', default='data/raw',
                       help='Raw data directory')
    parser.add_argument('--processed-dir', default='data/processed',
                       help='Processed data directory')
    
    args = parser.parse_args()
    
    print("\n" + "="*60)
    print(f"Disaster Classifier - Dataset Manager")
    print("="*60)
    
    if args.mode == 'dummy':
        print(f"\nMode: DUMMY (no Kaggle required)")
        success = create_dummy_data(args.num_per_class, args.raw_dir)
    else:
        print(f"\nMode: {args.mode.upper()}")
        print(f"Dataset: {args.dataset}")
        print(f"Images per class: {args.per_class}")
        success = download_samples(args.dataset, args.per_class, args.raw_dir)
    
    if success:
        print(f"\nPreparing data for training...")
        prepare_processed_dataset(args.raw_dir, args.processed_dir)
        print("="*60)
        print("✓ All done! Ready to train.\n")
    else:
        print("="*60)
        print("✗ Dataset setup failed.\n")
        sys.exit(1)


if __name__ == '__main__':
    main()
