"""
Download a small sample from a Kaggle dataset (N files per class).

Usage:
    python data/utils/download_kaggle_sample.py sarthaktandulje/disaster-damage-5class --per-class 20

Requires: `kaggle` CLI available in the project's venv (installed earlier) and
`kaggle.json` present in .kaggle or KAGGLE_CONFIG_DIR set.
"""
import argparse
import subprocess
import sys
from pathlib import Path

from kaggle.api.kaggle_api_extended import KaggleApi


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('dataset', help='owner/dataset-slug')
    parser.add_argument('--per-class', type=int, default=20,
                        help='Number of files to download per class')
    parser.add_argument('--dest', type=str, default='data/raw', help='Destination folder')
    args = parser.parse_args()

    api = KaggleApi()
    try:
        api.authenticate()
    except Exception as e:
        print('Failed to authenticate to Kaggle API:', e)
        sys.exit(2)

    files = api.dataset_list_files(args.dataset).files
    # Group by top-level class folder (assumes files like .../<class>/<file>)
    groups = {}
    for f in files:
        parts = f.name.split('/')
        if len(parts) >= 2:
            cls = parts[-2]
        else:
            cls = 'root'
        groups.setdefault(cls, []).append(f.name)

    dest_root = Path(args.dest)
    dest_root.mkdir(parents=True, exist_ok=True)

    kaggle_exe = Path.cwd() / '.venv' / 'Scripts' / 'kaggle.exe'
    if not kaggle_exe.exists():
        print('kaggle executable not found at', kaggle_exe)
        print('Ensure the kaggle package is installed in the venv')
        sys.exit(3)

    total_downloaded = 0
    for cls, file_list in groups.items():
        target_dir = dest_root / cls
        target_dir.mkdir(parents=True, exist_ok=True)
        to_download = file_list[:args.per_class]
        print(f'Downloading {len(to_download)} files for class "{cls}" into {target_dir}...')
        for fname in to_download:
            # Use kaggle CLI to download a single file and unzip it
            cmd = [str(kaggle_exe), 'datasets', 'download', '-d', args.dataset, '-f', fname, '-p', str(target_dir), '--unzip', '--force']
            try:
                subprocess.run(cmd, check=True)
                total_downloaded += 1
            except subprocess.CalledProcessError as e:
                print('Failed to download', fname, e)

    print(f'Finished. Total files downloaded: {total_downloaded}')


if __name__ == '__main__':
    main()
