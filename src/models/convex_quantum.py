"""
Convex Quantum Hybrid Models:
1. ConvexQuantumHybrid: CNN backbone → PCA → (Quantum || Convex SVM) → Fusion
2. QuantumSVMEnsemble: Ensemble voting between Quantum and SVM predictions
"""

import torch
import torch.nn as nn
import numpy as np
from sklearn.decomposition import PCA
import cvxpy as cp
from .cnn import DisasterCNN
from .quantum_layer import QuantumLayer
from .convex_svm import ConvexSVM
from .. import config


class ConvexQuantumHybrid(nn.Module):
    """
    CNN backbone → PCA → Parallel (Quantum Layer + Convex SVM) → Fusion Head
    
    Combines quantum computing and convex optimization for complementary learners.
    Quantum layer: good at capturing non-linear quantum features
    Convex SVM: globally optimal, interpretable, robust margins
    """
    
    def __init__(self, num_classes=config.NUM_CLASSES, 
                 pca_dim=config.N_QUBITS,
                 fusion_method='weighted_avg'):
        """
        Args:
            num_classes: number of target classes
            pca_dim: dimension after PCA (should equal N_QUBITS for angle encoding)
            fusion_method: 'weighted_avg', 'voting', or 'learned'
        """
        super().__init__()
        self.num_classes = num_classes
        self.pca_dim = pca_dim
        self.fusion_method = fusion_method
        
        # CNN backbone for feature extraction
        self.backbone = DisasterCNN(num_classes=num_classes).to(config.DEVICE)
        
        # PCA for dimensionality reduction
        self.pca = None  # Fitted after training begins
        
        # Quantum branch
        self.quantum = QuantumLayer(n_qubits=pca_dim).to(config.DEVICE)
        
        # Convex SVM (fitted separately)
        self.svm = None
        
        # Parallel classifiers
        self.quantum_classifier = nn.Linear(pca_dim, num_classes).to(config.DEVICE)
        
        # Fusion head (for learned fusion)
        if fusion_method == 'learned':
            self.fusion_head = nn.Sequential(
                nn.Linear(num_classes * 2, 256),
                nn.ReLU(),
                nn.Dropout(0.3),
                nn.Linear(256, num_classes)
            ).to(config.DEVICE)
        else:
            self.fusion_head = None
        
        # Fusion weights (learnable if using weighted_avg)
        if fusion_method == 'weighted_avg':
            self.fusion_weights = nn.Parameter(torch.tensor([0.5, 0.5]))
    
    def fit_pca(self, features_np):
        """
        Fit PCA on training features.
        
        Args:
            features_np: np.ndarray, (N, 512) - CNN features
        """
        self.pca = PCA(n_components=self.pca_dim)
        self.pca.fit(features_np)
    
    def fit_svm(self, features_torch, labels_torch):
        """
        Fit the convex SVM component.
        
        Args:
            features_torch: torch.Tensor, (N, pca_dim) - PCA features
            labels_torch: torch.Tensor, (N,) - integer labels
        """
        if self.pca is None:
            raise RuntimeError("PCA not fitted. Call fit_pca() first.")
        
        # Transform features through PCA
        features_np = features_torch.detach().cpu().numpy()
        reduced_np = self.pca.transform(features_np)
        
        # Normalize to [0, π]
        reduced_t = torch.from_numpy(reduced_np).float()
        reduced_min = reduced_t.min(dim=0, keepdim=True)[0]
        reduced_max = reduced_t.max(dim=0, keepdim=True)[0]
        reduced_norm = (reduced_t - reduced_min) / (reduced_max - reduced_min + 1e-8) * torch.pi
        
        # Fit SVM on reduced features
        self.svm = ConvexSVM(C=config.SVM_C)
        self.svm.fit(reduced_norm, labels_torch)
    
    def _preprocess_features(self, feats):
        """
        Apply PCA and normalization to raw CNN features.
        
        Args:
            feats: torch.Tensor, (B, 512) - raw CNN features
            
        Returns:
            reduced: torch.Tensor, (B, pca_dim) - PCA + normalized features
        """
        if self.pca is None:
            raise RuntimeError("PCA not fitted. Call fit_pca() before forward.")
        
        feats_np = feats.detach().cpu().numpy()
        reduced_np = self.pca.transform(feats_np)
        reduced_t = torch.from_numpy(reduced_np).float().to(config.DEVICE)
        
        # Normalize to [0, π]
        reduced_min = reduced_t.min(dim=0, keepdim=True)[0]
        reduced_max = reduced_t.max(dim=0, keepdim=True)[0]
        reduced_norm = (reduced_t - reduced_min) / (reduced_max - reduced_min + 1e-8) * torch.pi
        
        return reduced_norm
    
    def forward(self, x):
        """
        Forward pass.
        
        Args:
            x: torch.Tensor, (B, 3, H, W) - input images
            
        Returns:
            logits: torch.Tensor, (B, C) - fused predictions
            quantum_logits: torch.Tensor, (B, C) - quantum branch predictions
            svm_scores: torch.Tensor, (B, C) - SVM branch scores (if available)
        """
        # Step 1: CNN feature extraction
        _, feats = self.backbone(x)  # (B, 512)
        
        # Step 2: PCA + Normalization
        reduced = self._preprocess_features(feats)  # (B, pca_dim)
        
        # Step 3: Quantum branch
        q_out = self.quantum(reduced)  # (B, pca_dim)
        quantum_logits = self.quantum_classifier(q_out)  # (B, C)
        
        # Step 4: Fusion
        if self.svm is not None:
            # SVM branch available - use it
            svm_scores = self.svm.predict_scores(reduced)  # (B, C)
            
            if self.fusion_method == 'weighted_avg':
                weights = torch.softmax(self.fusion_weights, dim=0)
                logits = weights[0] * quantum_logits + weights[1] * svm_scores
            elif self.fusion_method == 'voting':
                # Hard voting
                q_pred = quantum_logits.argmax(dim=1)
                svm_pred = svm_scores.argmax(dim=1)
                logits = (quantum_logits + svm_scores) / 2.0
            elif self.fusion_method == 'learned':
                combined = torch.cat([quantum_logits, svm_scores], dim=1)
                logits = self.fusion_head(combined)
            else:
                logits = quantum_logits
        else:
            # SVM not fitted yet - use quantum only
            logits = quantum_logits
            svm_scores = None
        
        return logits, quantum_logits, svm_scores


class QuantumSVMEnsemble(nn.Module):
    """
    Ensemble model combining Quantum and SVM predictions via voting or weighted averaging.
    
    Both branches process the same CNN features using different approaches:
    - Quantum: Variational quantum circuit with RY/RZ gates
    - SVM: Globally optimal convex classifier
    """
    
    def __init__(self, num_classes=config.NUM_CLASSES, 
                 pca_dim=config.N_QUBITS,
                 ensemble_method='voting'):
        """
        Args:
            num_classes: number of target classes
            pca_dim: PCA dimension for both branches
            ensemble_method: 'voting' or 'weighted_avg'
        """
        super().__init__()
        self.num_classes = num_classes
        self.pca_dim = pca_dim
        self.ensemble_method = ensemble_method
        
        # CNN backbone
        self.backbone = DisasterCNN(num_classes=num_classes).to(config.DEVICE)
        
        # PCA
        self.pca = None
        
        # Quantum branch
        self.quantum = QuantumLayer(n_qubits=pca_dim).to(config.DEVICE)
        self.quantum_classifier = nn.Linear(pca_dim, num_classes).to(config.DEVICE)
        
        # SVM branch (fitted separately)
        self.svm = None
        
        # Ensemble weights (if using weighted voting)
        if ensemble_method == 'weighted_avg':
            self.ensemble_weights = nn.Parameter(torch.tensor([0.5, 0.5]))
    
    def fit_pca(self, features_np):
        """Fit PCA on training features."""
        self.pca = PCA(n_components=self.pca_dim)
        self.pca.fit(features_np)
    
    def fit_svm(self, features_torch, labels_torch):
        """Fit SVM on reduced features."""
        if self.pca is None:
            raise RuntimeError("PCA not fitted. Call fit_pca() first.")
        
        features_np = features_torch.detach().cpu().numpy()
        reduced_np = self.pca.transform(features_np)
        reduced_t = torch.from_numpy(reduced_np).float()
        
        # Normalize
        reduced_min = reduced_t.min(dim=0, keepdim=True)[0]
        reduced_max = reduced_t.max(dim=0, keepdim=True)[0]
        reduced_norm = (reduced_t - reduced_min) / (reduced_max - reduced_min + 1e-8) * torch.pi
        
        self.svm = ConvexSVM(C=config.SVM_C)
        self.svm.fit(reduced_norm, labels_torch)
    
    def _preprocess_features(self, feats):
        """Apply PCA and normalization."""
        if self.pca is None:
            raise RuntimeError("PCA not fitted.")
        
        feats_np = feats.detach().cpu().numpy()
        reduced_np = self.pca.transform(feats_np)
        reduced_t = torch.from_numpy(reduced_np).float().to(config.DEVICE)
        
        reduced_min = reduced_t.min(dim=0, keepdim=True)[0]
        reduced_max = reduced_t.max(dim=0, keepdim=True)[0]
        reduced_norm = (reduced_t - reduced_min) / (reduced_max - reduced_min + 1e-8) * torch.pi
        
        return reduced_norm
    
    def forward(self, x):
        """
        Forward pass with ensemble voting.
        
        Args:
            x: torch.Tensor, (B, 3, H, W) - input images
            
        Returns:
            ensemble_logits: torch.Tensor, (B, C) - ensemble predictions
            quantum_logits: torch.Tensor, (B, C) - quantum predictions
            svm_scores: torch.Tensor, (B, C) - SVM predictions (if available)
        """
        # Feature extraction
        _, feats = self.backbone(x)
        reduced = self._preprocess_features(feats)
        
        # Quantum branch
        q_out = self.quantum(reduced)
        quantum_logits = self.quantum_classifier(q_out)
        
        # Ensemble decision
        if self.svm is not None:
            svm_scores = self.svm.predict_scores(reduced)
            
            if self.ensemble_method == 'voting':
                # Simple average of logits
                ensemble_logits = (quantum_logits + svm_scores) / 2.0
            elif self.ensemble_method == 'weighted_avg':
                # Weighted average with learnable weights
                weights = torch.softmax(self.ensemble_weights, dim=0)
                ensemble_logits = weights[0] * quantum_logits + weights[1] * svm_scores
            else:
                ensemble_logits = quantum_logits
        else:
            ensemble_logits = quantum_logits
            svm_scores = None
        
        return ensemble_logits, quantum_logits, svm_scores
