"""
Multi-Dataset Kaggle Downloader for Disaster Classifier
Downloads and organizes specific disaster-related datasets from Kaggle.

Datasets:
  - Earthquake: https://www.kaggle.com/datasets/warcoder/earthquake-dataset
  - Cyclone: https://www.kaggle.com/datasets/sshubam/insat3d-infrared-raw-cyclone-images-20132021
  - Flood: https://www.kaggle.com/datasets/naiyakhalid/flood-prediction-dataset
  - Landslide: https://www.kaggle.com/datasets/tekbahadurkshetri/landslide4sense

Usage:
    python data/utils/download_disaster_datasets.py --per-class 50
    python data/utils/download_disaster_datasets.py --mode dummy  # Create dummy data
"""

import argparse
import os
import sys
from pathlib import Path
from typing import Dict, List
import shutil

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))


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
    print("  Get it from: https://www.kaggle.com/settings/account")
    return False


class DisasterDatasetDownloader:
    """Download and organize multiple disaster datasets from Kaggle."""
    
    DATASET_CONFIG = {
        'earthquake': {
            'kaggle_slug': 'warcoder/earthquake-dataset',
            'class_name': 'earthquake',
            'per_class_limit': 200  # Usually earthquakes have limited samples
        },
        'cyclone': {
            'kaggle_slug': 'sshubam/insat3d-infrared-raw-cyclone-images-20132021',
            'class_name': 'cyclone',
            'per_class_limit': 150
        },
        'flood': {
            'kaggle_slug': 'naiyakhalid/flood-prediction-dataset',
            'class_name': 'flood',
            'per_class_limit': 300
        },
        'landslide': {
            'kaggle_slug': 'tekbahadurkshetri/landslide4sense',
            'class_name': 'landslide',
            'per_class_limit': 250
        },
    }
    
    def __init__(self, raw_dir='data/raw', per_class=50):
        self.raw_dir = Path(raw_dir).resolve()
        self.per_class = min(per_class, 200)  # Cap at 200 per class
        
    def download_dataset(self, dataset_key: str) -> bool:
        """Download a specific dataset from Kaggle."""
        if dataset_key not in self.DATASET_CONFIG:
            print(f"✗ Unknown dataset: {dataset_key}")
            return False
        
        try:
            from kaggle.api.kaggle_api_extended import KaggleApi
        except ImportError:
            print("✗ kaggle package not found. Install: pip install kaggle")
            return False
        
        config = self.DATASET_CONFIG[dataset_key]
        dataset_slug = config['kaggle_slug']
        class_name = config['class_name']
        
        print(f"\n{'='*70}")
        print(f"Downloading: {dataset_key.upper()}")
        print(f"Kaggle slug: {dataset_slug}")
        print(f"{'='*70}")
        
        if not setup_kaggle_credentials():
            return False
        
        api = KaggleApi()
        try:
            api.authenticate()
        except Exception as e:
            print(f"✗ Kaggle authentication failed: {e}")
            return False
        
        try:
            # Create class directory
            class_dir = self.raw_dir / class_name
            class_dir.mkdir(parents=True, exist_ok=True)
            
            # List all files in dataset
            files_obj = api.dataset_list_files(dataset_slug)
            all_files = files_obj.files
            print(f"✓ Found {len(all_files)} files in dataset")
            
            # Filter image files (jpg, png, jpeg)
            image_files = [f for f in all_files 
                          if f.name.lower().endswith(('.jpg', '.jpeg', '.png'))]
            print(f"✓ Found {len(image_files)} image files")
            
            if not image_files:
                print("⚠️  No image files found. Trying to download all files...")
                image_files = all_files[:self.per_class]
            else:
                image_files = image_files[:self.per_class]
            
            # Download files
            downloaded_count = 0
            for i, file_obj in enumerate(image_files, 1):
                try:
                    filename = Path(file_obj.name).name
                    target_path = class_dir / filename
                    
                    if target_path.exists():
                        print(f"  [{i}/{len(image_files)}] {filename} (already exists)")
                    else:
                        api.dataset_download_file(
                            dataset_slug,
                            file_obj.name,
                            path=str(class_dir),
                            quiet=True
                        )
                        print(f"  [{i}/{len(image_files)}] ✓ {filename}")
                        downloaded_count += 1
                except Exception as e:
                    print(f"  [{i}/{len(image_files)}] ✗ {filename}: {str(e)[:50]}")
            
            print(f"✓ {dataset_key}: Downloaded {downloaded_count}/{len(image_files)} files")
            return True
            
        except Exception as e:
            print(f"✗ Error downloading {dataset_key}: {e}")
            return False
    
    def download_all(self) -> bool:
        """Download all disaster datasets."""
        print("\n" + "="*70)
        print("DISASTER DATASETS - MULTI DOWNLOADER")
        print("="*70)
        print(f"Destination: {self.raw_dir}")
        print(f"Per class limit: {self.per_class}")
        
        results = {}
        for dataset_key in self.DATASET_CONFIG.keys():
            results[dataset_key] = self.download_dataset(dataset_key)
        
        print("\n" + "="*70)
        print("DOWNLOAD SUMMARY")
        print("="*70)
        for dataset_key, success in results.items():
            status = "✓ SUCCESS" if success else "✗ FAILED"
            print(f"  {dataset_key.upper():12} {status}")
        
        return all(results.values())


def create_dummy_data(per_class: int = 20, raw_dir: str = 'data/raw'):
    """Create dummy disaster images for testing without Kaggle."""
    import numpy as np
    from PIL import Image
    
    raw_path = Path(raw_dir).resolve()
    raw_path.mkdir(parents=True, exist_ok=True)
    
    classes = ['earthquake', 'cyclone', 'flood', 'landslide', 'normal']
    
    print(f"\n{'='*70}")
    print("Creating DUMMY Dataset")
    print(f"{'='*70}")
    print(f"Classes: {', '.join(classes)}")
    print(f"Images per class: {per_class}")
    print(f"Destination: {raw_path}")
    
    for class_name in classes:
        class_dir = raw_path / class_name
        class_dir.mkdir(parents=True, exist_ok=True)
        
        for i in range(per_class):
            # Create random RGB image (simulating satellite/disaster images)
            img_array = np.random.randint(50, 200, (224, 224, 3), dtype=np.uint8)
            
            # Add some patterns to make it more realistic
            img_array[50:100, 50:100] = np.random.randint(100, 255, (50, 50, 3))
            
            img = Image.fromarray(img_array, 'RGB')
            img_path = class_dir / f"dummy_{i:04d}.jpg"
            img.save(img_path)
        
        print(f"  ✓ {class_name}: {per_class} dummy images")
    
    print(f"✓ Dummy dataset created successfully!\n")
    return True


def prepare_processed_dataset(raw_dir: str = 'data/raw',
                             processed_dir: str = 'data/processed'):
    """Copy from raw to processed directory with organization."""
    raw_path = Path(raw_dir).resolve()
    processed_path = Path(processed_dir).resolve()
    
    if not raw_path.exists():
        print(f"✗ Raw data not found at {raw_path}")
        return False
    
    print(f"\n{'='*70}")
    print("Organizing Dataset for Training")
    print(f"{'='*70}")
    print(f"Source: {raw_path}")
    print(f"Destination: {processed_path}")
    
    processed_path.mkdir(parents=True, exist_ok=True)
    
    total_files = 0
    # Copy class directories
    for class_dir in sorted(raw_path.iterdir()):
        if class_dir.is_dir():
            dest_class = processed_path / class_dir.name
            
            # Remove if exists
            if dest_class.exists():
                shutil.rmtree(dest_class)
            
            # Copy directory
            shutil.copytree(class_dir, dest_class)
            
            file_count = len(list(dest_class.glob('*')))
            total_files += file_count
            
            print(f"  ✓ {class_dir.name:12} {file_count:4} files")
    
    print(f"\nTotal: {total_files} images")
    print(f"✓ Dataset ready for training!\n")
    return True


def main():
    parser = argparse.ArgumentParser(
        description='Download and organize disaster datasets from Kaggle'
    )
    
    parser.add_argument('--mode', choices=['download', 'dummy', 'prepare'],
                       default='download',
                       help='Mode: download (from Kaggle), dummy (test data), prepare (organize)')
    parser.add_argument('--per-class', type=int, default=50,
                       help='Images per class to download')
    parser.add_argument('--dataset', type=str, default='all',
                       choices=['all', 'earthquake', 'cyclone', 'flood', 'landslide'],
                       help='Which dataset to download (default: all)')
    parser.add_argument('--raw-dir', default='data/raw',
                       help='Raw data directory')
    parser.add_argument('--processed-dir', default='data/processed',
                       help='Processed data directory')
    
    args = parser.parse_args()
    
    if args.mode == 'dummy':
        success = create_dummy_data(args.per_class, args.raw_dir)
    elif args.mode == 'prepare':
        success = prepare_processed_dataset(args.raw_dir, args.processed_dir)
    else:  # download
        downloader = DisasterDatasetDownloader(args.raw_dir, args.per_class)
        
        if args.dataset == 'all':
            success = downloader.download_all()
        else:
            success = downloader.download_dataset(args.dataset)
        
        if success:
            prepare_processed_dataset(args.raw_dir, args.processed_dir)
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
