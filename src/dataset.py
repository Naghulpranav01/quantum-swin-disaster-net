import os
import torch
from pathlib import Path
from torchvision import transforms
from torch.utils.data import DataLoader, random_split
from torchvision.datasets import ImageFolder
from . import config
import warnings

def get_transforms(train: bool = True):
    """Standard augmentation + normalisation."""
    if train:
        aug = transforms.Compose([
            transforms.RandomResizedCrop(config.IMG_SIZE, scale=(0.8, 1.0)),
            transforms.RandomHorizontalFlip(),
            transforms.RandomVerticalFlip(),
            transforms.RandomRotation(degrees=15),
            transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406],
                                 std =[0.229, 0.224, 0.225])
        ])
    else:
        aug = transforms.Compose([
            transforms.Resize((config.IMG_SIZE, config.IMG_SIZE)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406],
                                 std =[0.229, 0.224, 0.225])
        ])
    return aug

def build_dataloaders(split_ratio=(0.7, 0.15, 0.15), data_mode='processed'):
    """
    Returns train/val/test DataLoaders.
    
    Args:
        split_ratio: (train_ratio, val_ratio, test_ratio)
        data_mode: 'processed' (default), 'raw', or 'auto' (auto-detect)
    
    Data organisation:
        processed/ or raw/
            class_0/
            class_1/
            …
    """
    # Auto-detect data source
    if data_mode == 'auto':
        processed_path = Path(config.DATA_DIR)
        raw_path = Path(config.RAW_DIR)
        
        if processed_path.exists() and len(list(processed_path.glob('*/*'))) > 0:
            data_dir = str(processed_path)
            print(f"Using processed data from {data_dir}")
        elif raw_path.exists() and len(list(raw_path.glob('*/*'))) > 0:
            data_dir = str(raw_path)
            print(f"Using raw data from {data_dir}")
        else:
            raise FileNotFoundError(
                f"No image data found in {processed_path} or {raw_path}\n"
                f"Please run: python data/utils/kaggle_dataset_manager.py"
            )
    elif data_mode == 'raw':
        data_dir = config.RAW_DIR
        if not Path(data_dir).exists() or len(list(Path(data_dir).glob('*/*'))) == 0:
            raise FileNotFoundError(
                f"No data in raw directory: {data_dir}\n"
                f"Run: python data/utils/kaggle_dataset_manager.py"
            )
    else:  # 'processed'
        data_dir = config.DATA_DIR
        if not Path(data_dir).exists() or len(list(Path(data_dir).glob('*/*'))) == 0:
            raise FileNotFoundError(
                f"No data in processed directory: {data_dir}\n"
                f"Run: python data/utils/kaggle_dataset_manager.py"
            )
    
    full_dataset = ImageFolder(root=data_dir,
                               transform=get_transforms(train=True))

    print(f"Loaded {len(full_dataset)} images from {len(full_dataset.classes)} classes")
    
    # class‑balancing – optional oversample
    class_counts = [len(full_dataset.targets) // config.NUM_CLASSES] * config.NUM_CLASSES

    total = len(full_dataset)
    train_len = int(split_ratio[0] * total)
    val_len   = int(split_ratio[1] * total)
    test_len  = total - train_len - val_len

    train_set, val_set, test_set = random_split(
        full_dataset, [train_len, val_len, test_len],
        generator=torch.Generator().manual_seed(config.SEED)
    )

    # use *different* transforms for val/test (no augmentation)
    val_set.dataset.transform = get_transforms(train=False)
    test_set.dataset.transform = get_transforms(train=False)

    train_loader = DataLoader(train_set, batch_size=config.BATCH_SIZE,
                              shuffle=True, num_workers=config.NUM_WORKERS,
                              pin_memory=True)
    val_loader   = DataLoader(val_set, batch_size=config.BATCH_SIZE,
                              shuffle=False, num_workers=config.NUM_WORKERS,
                              pin_memory=True)
    test_loader  = DataLoader(test_set, batch_size=config.BATCH_SIZE,
                              shuffle=False, num_workers=config.NUM_WORKERS,
                              pin_memory=True)

    return train_loader, val_loader, test_loader