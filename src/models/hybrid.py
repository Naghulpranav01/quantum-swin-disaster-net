"""
Hybrid model combining CNN backbone with quantum and/or convex SVM heads.
"""
import torch
import torch.nn as nn
import torch.nn.functional as F
from sklearn.decomposition import PCA
from .cnn import DisasterCNN
from .quantum_layer import QuantumLayer
from .. import config


class CNNQuantumHybrid(nn.Module):
    """
    CNN backbone → linear PCA → QuantumLayer → final linear classifier.
    Optionally includes PCA dimensionality reduction before quantum encoding.
    """
    
    def __init__(self, num_classes=config.NUM_CLASSES,
                 pca_dim=config.N_QUBITS, use_quantum=True):
        """
        Args:
            num_classes: int - number of output classes
            pca_dim: int - dimension after PCA (should equal N_QUBITS for angle encoding)
            use_quantum: bool - whether to use quantum layer or just PCA+linear
        """
        super().__init__()
        self.backbone = DisasterCNN(num_classes=num_classes).to(config.DEVICE)
        self.pca = None  # Fitted after training begins
        self.pca_dim = pca_dim
        self.use_quantum = use_quantum
        
        if use_quantum:
            self.quantum = QuantumLayer(n_qubits=pca_dim).to(config.DEVICE)
        else:
            self.quantum = nn.Identity()
        
        self.classifier = nn.Linear(pca_dim, num_classes).to(config.DEVICE)

    def fit_pca(self, features_np):
        """
        Fit PCA on training features (call once before training).
        
        Args:
            features_np: np.ndarray, (N, 512) - unnormalized CNN features
        """
        self.pca = PCA(n_components=self.pca_dim)
        self.pca.fit(features_np)

    def forward(self, x):
        """
        Args:
            x: torch.Tensor, (B, 3, H, W) - input images
            
        Returns:
            logits: (B, C) - class logits
            q_out: (B, pca_dim) - quantum feature output (or PCA if no quantum)
        """
        if self.pca is None:
            raise RuntimeError("PCA not fitted. Call fit_pca() before forward pass.")
        
        logits, feats = self.backbone(x)  # feats: (B, 512)
        
        # PCA transformation (runs on CPU numpy)
        feats_np = feats.detach().cpu().numpy()
        reduced = torch.from_numpy(self.pca.transform(feats_np)).float().to(config.DEVICE)
        
        # Normalize to [0, π] for angle encoding (important for quantum circuits)
        reduced_min = reduced.min(dim=0, keepdim=True)[0]
        reduced_max = reduced.max(dim=0, keepdim=True)[0]
        reduced = (reduced - reduced_min) / (reduced_max - reduced_min + 1e-8) * torch.pi
        
        # Quantum layer (or identity if not using quantum)
        if self.use_quantum:
            q_out = self.quantum(reduced)  # (B, pca_dim)
        else:
            q_out = reduced
        
        # Final classification layer
        out = self.classifier(q_out)  # (B, NUM_CLASSES)
        
        return out, q_out


class CNNSVMHybrid(nn.Module):
    """
    CNN backbone + Convex SVM head.
    The SVM is not a torch.Module; it's fitted separately via CVXPY.
    """
    
    def __init__(self, num_classes=config.NUM_CLASSES):
        super().__init__()
        self.backbone = DisasterCNN(num_classes=num_classes).to(config.DEVICE)
        self.svm = None  # Fitted separately

    def forward(self, x):
        """
        Args:
            x: torch.Tensor, (B, 3, H, W) - input images
            
        Returns:
            logits: (B, C) - CNN logits
            feats: (B, 512) - feature representation
        """
        logits, feats = self.backbone(x)
        return logits, feats

    def predict_with_svm(self, feats):
        """
        Predict using the fitted SVM head.
        
        Args:
            feats: torch.Tensor, (B, 512) - features from backbone
            
        Returns:
            predictions: torch.Tensor, (B,) - predicted class indices
        """
        if self.svm is None:
            raise RuntimeError("SVM not fitted. Fit via external CVXPY solver first.")
        return self.svm.predict(feats)


class FullHybridModel(nn.Module):
    """
    CNN + Convex SVM + Quantum hybrid model.
    Combines all three components with a unified loss function.
    """
    
    def __init__(self, num_classes=config.NUM_CLASSES,
                 pca_dim=config.N_QUBITS, use_svm=True, use_quantum=True):
        super().__init__()
        self.backbone = DisasterCNN(num_classes=num_classes).to(config.DEVICE)
        self.pca = None  # Fitted after training begins
        self.pca_dim = pca_dim
        self.use_svm = use_svm
        self.use_quantum = use_quantum
        
        if use_quantum:
            self.quantum = QuantumLayer(n_qubits=pca_dim).to(config.DEVICE)
        else:
            self.quantum = nn.Identity()
        
        self.classifier = nn.Linear(pca_dim, num_classes).to(config.DEVICE)
        self.svm = None  # Fitted separately

    def fit_pca(self, features_np):
        """Fit PCA on training features."""
        self.pca = PCA(n_components=self.pca_dim)
        self.pca.fit(features_np)

    def forward(self, x):
        """
        Args:
            x: torch.Tensor, (B, 3, H, W)
            
        Returns:
            logits: (B, C) - class logits
            feats: (B, 512) - CNN features
            q_out: (B, pca_dim) - quantum features
        """
        if self.pca is None:
            raise RuntimeError("PCA not fitted. Call fit_pca() before forward pass.")
        
        logits, feats = self.backbone(x)
        
        # PCA transformation
        feats_np = feats.detach().cpu().numpy()
        reduced = torch.from_numpy(self.pca.transform(feats_np)).float().to(config.DEVICE)
        
        # Normalize to [0, π]
        reduced_min = reduced.min(dim=0, keepdim=True)[0]
        reduced_max = reduced.max(dim=0, keepdim=True)[0]
        reduced = (reduced - reduced_min) / (reduced_max - reduced_min + 1e-8) * torch.pi
        
        # Quantum layer
        if self.use_quantum:
            q_out = self.quantum(reduced)
        else:
            q_out = reduced
        
        # Final classifier
        out = self.classifier(q_out)
        
        return out, feats, q_out