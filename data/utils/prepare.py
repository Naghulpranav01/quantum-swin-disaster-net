"""
Data preparation script for DisasterClassifier.
Converts raw disaster dataset into torchvision ImageFolder format.

Usage:
    python data/utils/prepare.py --raw-dir data/raw --output-dir data/processed
"""
import os
import shutil
import argparse
from pathlib import Path


def prepare_data(raw_dir, output_dir, class_names=None):
    """
    Prepare data by organizing into torchvision ImageFolder format.
    
    Expects raw directory structure:
        raw/
            Flood/ (contains flood images)
            Fire/
            Earthquake/
            Cyclone/
            Landslide/
            Normal/
    
    Creates output structure:
        processed/
            Flood/
            Fire/
            Earthquake/
            Cyclone/
            Landslide/
            Normal/
    """
    raw_path = Path(raw_dir)
    output_path = Path(output_dir)
    
    if not raw_path.exists():
        print(f"Error: Raw directory {raw_dir} does not exist!")
        return False
    
    # Auto-detect class names if not provided
    if class_names is None:
        class_names = [d.name for d in raw_path.iterdir() if d.is_dir()]
    
    print(f"Found {len(class_names)} classes: {class_names}")
    
    # Create output directories and copy files
    class_counts = {}
    for class_name in class_names:
        class_dir = raw_path / class_name
        output_class_dir = output_path / class_name
        
        if not class_dir.exists():
            print(f"Warning: Class directory {class_dir} not found, skipping...")
            continue
        
        # Create output class directory
        output_class_dir.mkdir(parents=True, exist_ok=True)
        
        # Copy all images
        image_files = list(class_dir.glob('*/*.jpg')) + \
                      list(class_dir.glob('*/*.png')) + \
                      list(class_dir.glob('*.jpg')) + \
                      list(class_dir.glob('*.png'))
        
        count = 0
        for img_file in image_files:
            try:
                output_file = output_class_dir / img_file.name
                # Avoid conflicts by incrementing filename if needed
                if output_file.exists():
                    stem = output_file.stem
                    suffix = output_file.suffix
                    i = 1
                    while (output_class_dir / f"{stem}_{i}{suffix}").exists():
                        i += 1
                    output_file = output_class_dir / f"{stem}_{i}{suffix}"
                
                shutil.copy2(img_file, output_file)
                count += 1
            except Exception as e:
                print(f"Error copying {img_file}: {e}")
        
        class_counts[class_name] = count
        print(f"  {class_name:15s}: {count:5d} images")
    
    # Print class distribution
    print("\nClass Distribution:")
    print("-" * 40)
    total = sum(class_counts.values())
    for class_name, count in class_counts.items():
        pct = 100.0 * count / total if total > 0 else 0
        print(f"  {class_name:15s}: {count:5d} ({pct:5.1f}%)")
    print(f"  {'Total':15s}: {total:5d}")
    
    # Check for class imbalance
    if class_counts:
        max_count = max(class_counts.values())
        min_count = min(class_counts.values())
        imbalance_ratio = max_count / min_count if min_count > 0 else float('inf')
        print(f"\nClass Imbalance Ratio: {imbalance_ratio:.2f}x")
        
        if imbalance_ratio > 1.5:
            print("⚠️  Warning: Significant class imbalance detected!")
            print("   Consider using WeightedRandomSampler in the DataLoader.")
    
    print(f"\n✓ Data preparation complete!")
    print(f"  Output directory: {output_dir}")
    
    return True


def main():
    parser = argparse.ArgumentParser(
        description='Prepare DisasterClassifier dataset.')
    
    parser.add_argument('--raw-dir', type=str,
                        default='data/raw',
                        help='Path to raw data directory')
    parser.add_argument('--output-dir', type=str,
                        default='data/processed',
                        help='Path to output directory')
    
    args = parser.parse_args()
    
    prepare_data(args.raw_dir, args.output_dir)


if __name__ == '__main__':
    main()
