"""
Download Kaggle dataset helper.

This script looks for Kaggle credentials in the following order:
 - environment variable `KAGGLE_CONFIG_DIR` (folder containing `kaggle.json`)
 - project-local `.kaggle/kaggle.json`
 - user-home `.kaggle/kaggle.json`

If credentials are found, it will download and unzip the requested dataset
into `data/raw`.

Usage:
    python data/utils/download_kaggle.py sarthaktandulje/disaster-damage-5class
"""
import os
import sys
from pathlib import Path

def find_kaggle_config():
    # 1) KAGGLE_CONFIG_DIR env var
    env_dir = os.environ.get('KAGGLE_CONFIG_DIR')
    if env_dir:
        p = Path(env_dir) / 'kaggle.json'
        if p.exists():
            return str(p.parent)

    # 2) project-local .kaggle
    proj = Path.cwd() / '.kaggle' / 'kaggle.json'
    if proj.exists():
        return str(proj.parent)

    # 3) user-home .kaggle
    home = Path.home() / '.kaggle' / 'kaggle.json'
    if home.exists():
        return str(home.parent)

    return None


def download_dataset(dataset_slug, dest='data/raw'):
    cfg_dir = find_kaggle_config()
    if not cfg_dir:
        print('Kaggle credentials not found. Please place kaggle.json in one of:')
        print(' - set KAGGLE_CONFIG_DIR to a folder containing kaggle.json')
        print(' - project .kaggle/kaggle.json')
        print(' - user home ~/.kaggle/kaggle.json')
        return False

    # Ensure kaggle package is available
    try:
        from kaggle.api.kaggle_api_extended import KaggleApi
    except Exception as e:
        print('kaggle package not available in the environment:', e)
        return False

    os.environ['KAGGLE_CONFIG_DIR'] = cfg_dir

    api = KaggleApi()
    try:
        api.authenticate()
    except Exception as e:
        print('Failed to authenticate to Kaggle API:', e)
        return False

    dest_path = Path(dest)
    dest_path.mkdir(parents=True, exist_ok=True)

    print(f"Downloading dataset {dataset_slug} to {dest_path} ...")
    try:
        api.dataset_download_files(dataset_slug, path=str(dest_path), unzip=True)
        print('Download complete.')
        return True
    except Exception as e:
        print('Download failed:', e)
        return False


def main():
    if len(sys.argv) < 2:
        print('Usage: python data/utils/download_kaggle.py <owner/dataset-slug>')
        sys.exit(1)
    dataset = sys.argv[1]
    ok = download_dataset(dataset)
    if not ok:
        sys.exit(2)


if __name__ == '__main__':
    main()
