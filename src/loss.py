"""
Hybrid loss combining CNN cross-entropy, SVM hinge loss, and quantum regularization.
"""
import torch
import torch.nn as nn
from . import config


class HybridLoss(nn.Module):
    """
    Combined loss for the full hybrid model:
    L = λ_CE * CE(y, logits) + λ_SVM * hinge_loss + λ_Q * ||θ_quantum||^2
    """
    
    def __init__(self, lambda_ce=config.LAMBDA_CE, lambda_svm=config.LAMBDA_SVM,
                 lambda_q=config.LAMBDA_QUANTUM_REG):
        super().__init__()
        self.ce_loss = nn.CrossEntropyLoss()
        self.lambda_ce = lambda_ce
        self.lambda_svm = lambda_svm
        self.lambda_q = lambda_q

    def forward(self, logits, targets, svm_scores=None, quantum_params=None):
        """
        Args:
            logits: torch.Tensor, (B, C) - class logits from CNN
            targets: torch.Tensor, (B,) - ground truth labels
            svm_scores: torch.Tensor, (B, C) - optional SVM decision function values
            quantum_params: list of torch.Tensor - optional quantum layer parameters
            
        Returns:
            loss: torch.Tensor, scalar
        """
        # Cross-entropy loss (CNN soft-max)
        ce_loss = self.ce_loss(logits, targets)
        total_loss = self.lambda_ce * ce_loss
        
        # Optional SVM hinge loss
        if svm_scores is not None:
            hinge_loss = self._compute_hinge_loss(svm_scores, targets)
            total_loss += self.lambda_svm * hinge_loss
        
        # Optional quantum regularization (L2 on angles)
        if quantum_params is not None:
            q_reg = self._compute_quantum_regularization(quantum_params)
            total_loss += self.lambda_q * q_reg
        
        return total_loss

    def _compute_hinge_loss(self, scores, targets):
        """
        Compute one-vs-rest hinge loss.
        
        Args:
            scores: (B, C) - decision function values
            targets: (B,) - true labels
            
        Returns:
            hinge_loss: scalar
        """
        batch_size, num_classes = scores.shape
        one_hot_targets = torch.zeros_like(scores)
        one_hot_targets.scatter_(1, targets.unsqueeze(1), 1.0)
        
        # Hinge loss: max(0, 1 - y * scores)
        margins = 1.0 - one_hot_targets * scores
        hinge = torch.clamp(margins, min=0).sum(dim=1).mean()
        
        return hinge

    def _compute_quantum_regularization(self, quantum_params):
        """
        Compute L2 regularization on quantum parameters.
        
        Args:
            quantum_params: list of torch.Tensor
            
        Returns:
            regularization: scalar
        """
        reg = 0.0
        for param in quantum_params:
            reg += torch.sum(param ** 2)
        return reg / len(quantum_params) if quantum_params else 0.0


class CELoss(nn.Module):
    """Simple cross-entropy loss wrapper."""
    
    def __init__(self):
        super().__init__()
        self.loss_fn = nn.CrossEntropyLoss()

    def forward(self, logits, targets):
        """
        Args:
            logits: (B, C)
            targets: (B,)
            
        Returns:
            loss: scalar
        """
        return self.loss_fn(logits, targets)
