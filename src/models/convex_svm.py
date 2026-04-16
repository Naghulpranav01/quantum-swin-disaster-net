"""
Convex SVM head solved via CVXPY (one-vs-rest formulation).
The optimization is globally optimal and reproducible.
"""
import cvxpy as cp
import torch
import numpy as np
from .. import config


class ConvexSVM:
    """
    Linear multi-class SVM solved via the one-vs-rest formulation.
    The optimization is convex (quadratic) and solved deterministically with CVXPY.
    """
    
    def __init__(self, C=config.SVM_C):
        """
        Args:
            C: float - regularization strength (trade-off between margin and loss)
        """
        self.C = C
        self.W = None  # (num_classes, feat_dim) weight matrix
        self.b = None  # (num_classes,) bias terms (optional)

    def fit(self, X, y):
        """
        Solve the convex SVM problem via CVXPY.
        
        Args:
            X: torch.Tensor or np.ndarray, (N, d) - features from CNN
            y: torch.Tensor or np.ndarray, (N,) - integer labels in [0, C-1]
        """
        # Convert to numpy if necessary
        if isinstance(X, torch.Tensor):
            X_np = X.detach().cpu().numpy()
        else:
            X_np = X
            
        if isinstance(y, torch.Tensor):
            y_np = y.detach().cpu().numpy().astype(int)
        else:
            y_np = y.astype(int)

        N, d = X_np.shape
        n_classes = config.NUM_CLASSES

        # Decision variables
        W = cp.Variable((n_classes, d))
        xi = cp.Variable((N, n_classes))

        # One-hot encoding of labels
        Y_one_hot = np.eye(n_classes)[y_np]  # (N, C)
        
        # Margins: 1 - y_i^T (W^T x_i) for correct class, 1 + y_i^T (W^T x_i) for wrong classes
        scores = X_np @ W.T  # (N, C)
        
        # Hinge loss constraints: ξ_i,j >= 1 - y_i,j * score_i,j
        # For correct class (y_i,j = 1): ξ_i,j >= 1 - score_i,j
        # For wrong class (y_i,j = 0): ξ_i,j >= 1 + score_i,j
        margin = Y_one_hot - (1 - Y_one_hot) * 2  # {+1: correct, -1: wrong}
        hinge_constraints = [
            xi[i, j] >= 1 - margin[i, j] * scores[i, j]
            for i in range(N) for j in range(n_classes)
        ]

        # Objective: lambda ||W||_F^2 + sum(xi)
        objective = cp.Minimize(
            self.C * cp.sum_squares(W) + cp.sum(xi)
        )

        # Problem and solver
        problem = cp.Problem(objective, hinge_constraints)
        try:
            problem.solve(solver=cp.OSQP, eps_abs=1e-4, eps_rel=1e-4, verbose=False)
        except Exception:
            # Fallback to slower solver if OSQP fails
            problem.solve(solver=cp.SCS, verbose=False)

        # Store the solution
        if W.value is not None:
            self.W = torch.from_numpy(W.value).float().to(config.DEVICE)
        else:
            raise RuntimeError("SVM optimization failed to converge")

    def predict(self, X):
        """
        Predict class labels using the learned weight matrix.
        
        Args:
            X: torch.Tensor, (B, d) - features
            
        Returns:
            torch.Tensor, (B,) - predicted class indices
        """
        if self.W is None:
            raise RuntimeError("SVM model not fitted. Call fit() first.")
        
        # Move X to device if needed
        if not isinstance(X, torch.Tensor):
            X = torch.from_numpy(X).float()
        X = X.to(config.DEVICE)
        
        # Compute scores and predict
        scores = X @ self.W.t()  # (B, C)
        return scores.argmax(dim=1)

    def decision_function(self, X):
        """
        Compute decision function values (raw scores).
        
        Args:
            X: torch.Tensor, (B, d) - features
            
        Returns:
            torch.Tensor, (B, C) - decision function values
        """
        if self.W is None:
            raise RuntimeError("SVM model not fitted. Call fit() first.")
        
        if not isinstance(X, torch.Tensor):
            X = torch.from_numpy(X).float()
        X = X.to(config.DEVICE)
        
        return X @ self.W.t()
    
    def predict_scores(self, X):
        """
        Get normalized probability-like scores using softmax on decision function.
        
        Args:
            X: torch.Tensor or np.ndarray, (B, d) - features
            
        Returns:
            torch.Tensor, (B, C) - softmax scores
        """
        import torch.nn.functional as F
        scores = self.decision_function(X)
        return F.softmax(scores, dim=1)