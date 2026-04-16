import os
import random
import numpy as np
import torch

# ----------------------------------------------------------------------
# Reproducibility
# ----------------------------------------------------------------------
SEED = 42
def set_seed(seed: int = SEED):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    # deterministic CuDNN (may reduce speed a bit)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False

set_seed()

# ----------------------------------------------------------------------
# Paths
# ----------------------------------------------------------------------
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DATA_DIR = os.path.join(ROOT_DIR, 'data', 'processed')
RAW_DIR  = os.path.join(ROOT_DIR, 'data', 'raw')
RESULTS_DIR = os.path.join(ROOT_DIR, 'experiments', 'results')
FIGURES_DIR = os.path.join(RESULTS_DIR, 'figures')
CHECKPOINTS_DIR = os.path.join(RESULTS_DIR, 'checkpoints')

# Create directories if they don't exist
for dir_path in [DATA_DIR, RAW_DIR, RESULTS_DIR, FIGURES_DIR, CHECKPOINTS_DIR]:
    os.makedirs(dir_path, exist_ok=True)

# ----------------------------------------------------------------------
# Dataset parameters
# ----------------------------------------------------------------------
IMG_SIZE = 224                     # 224×224 RGB (standard for CNN)
NUM_CLASSES = 7                    # Flood, Fire, Earthquake, Cyclone, Landslide, Normal, disaster_dataset
BATCH_SIZE = 64
NUM_WORKERS = 4

# ----------------------------------------------------------------------
# Optimisation
# ----------------------------------------------------------------------
DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
BASE_LR = 3e-4
WEIGHT_DECAY = 1e-4
EARLY_PATIENCE = 10                # epochs w/o improvement before stop
MAX_EPOCHS = 120

# ----------------------------------------------------------------------
# Dataset class names
# ----------------------------------------------------------------------
CLASS_NAMES = ['Flood', 'Fire', 'Earthquake', 'Cyclone', 'Landslide', 'Normal', 'DisasterDataset']

# ----------------------------------------------------------------------
# Available models
# ----------------------------------------------------------------------
AVAILABLE_MODELS = ['cnn', 'quantum', 'svm', 'hybrid', 'convex_quantum']

# ----------------------------------------------------------------------
# Quantum parameters
# ----------------------------------------------------------------------
N_QUBITS = 4
N_Q_LAYERS = 2
Q_LEARNING_RATE = 5e-4
Q_OPTIMIZER = 'AdamW'             # can be Adam, RMSprop, etc.

# ----------------------------------------------------------------------
# SVM parameters
# ----------------------------------------------------------------------
SVM_C = 0.5                        # Regularization strength for convex SVM

# ----------------------------------------------------------------------
# Loss weights (for hybrid model)
# ----------------------------------------------------------------------
LAMBDA_CE = 1.0                    # Cross-entropy weight
LAMBDA_SVM = 0.1                   # SVM hinge loss weight
LAMBDA_QUANTUM_REG = 0.01          # Quantum parameter regularization weight