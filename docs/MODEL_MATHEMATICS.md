# Mathematical Formulations of Models

This document provides detailed mathematical expressions for all models used in the Disaster Classifier project.

---

## 1. CNN Model (DisasterCNN)

The DisasterCNN is a lightweight convolutional neural network (≈2.1M parameters) used as a standalone baseline or feature extractor for downstream heads.

### Architecture Components

#### 1.1 Convolutional Block

A single convolutional block consists of 4 operations:

$$\text{ConvBlock}(x) = \text{Dropout}(\text{Activation}(\text{BatchNorm}(\text{Conv}(x))))$$

**Convolution Operation:**
$$y = x * w + b$$

where:
- $x \in \mathbb{R}^{B \times C_{in} \times H \times W}$ is the input
- $w \in \mathbb{R}^{C_{out} \times C_{in} \times K \times K}$ is the kernel (weight matrix)
- $b \in \mathbb{R}^{C_{out}}$ is the bias
- $*$ denotes the 2D convolution operation
- $B$ is batch size, $C_{in}$ and $C_{out}$ are input/output channels, $H$ and $W$ are spatial dimensions

**Batch Normalization:**
$$\hat{y} = \gamma \cdot \frac{y - \mu_B}{\sqrt{\sigma_B^2 + \epsilon}} + \beta$$

where:
- $\mu_B$ is the batch mean
- $\sigma_B^2$ is the batch variance
- $\gamma$ and $\beta$ are learnable parameters
- $\epsilon$ is a small constant for numerical stability

**Activation Function:**
$$z = \text{ReLU}(y) = \max(0, y)$$

or with GELU:
$$z = \text{GELU}(y) = y \cdot \Phi(y)$$

where $\Phi$ is the cumulative distribution function of the standard normal distribution.

**Dropout:**
$$z_{out} = \begin{cases}
\frac{z}{1-p} & \text{with probability } 1-p \\
0 & \text{with probability } p
\end{cases}$$

where $p$ is the dropout rate.

#### 1.2 Feature Extraction

The feature extraction pipeline is:

$$\text{Features} = \text{GlobalAvgPool}(\text{ConvBlock}_8(\cdots \text{ConvBlock}_1(\text{Input})))$$

**Global Average Pooling:**
$$f_j = \frac{1}{H \times W} \sum_{h=1}^{H} \sum_{w=1}^{W} x_{h,w,j}$$

where $f_j$ is the pooled value for channel $j$.

#### 1.3 Classification Head

$$\text{logits} = W \cdot f + b$$

where:
- $f \in \mathbb{R}^{512}$ is the feature vector
- $W \in \mathbb{R}^{C \times 512}$ is the weight matrix
- $b \in \mathbb{R}^{C}$ is the bias
- $C$ is the number of classes

**Loss Function (Cross-Entropy):**
$$L_{\text{CE}} = -\sum_{i=1}^{B} \sum_{j=1}^{C} y_{i,j} \log(\hat{y}_{i,j})$$

where:
- $y_{i,j}$ is the one-hot encoded true label
- $\hat{y}_{i,j} = \frac{\exp(\text{logits}_{i,j})}{\sum_{k=1}^{C} \exp(\text{logits}_{i,k})}$ is the predicted probability

---

## 2. Convex SVM Model

The Convex SVM is a linear multi-class support vector machine solved via the one-vs-rest formulation using convex optimization.

### Problem Formulation

#### 2.1 One-vs-Rest SVM

For each class $c \in \{1, 2, \ldots, C\}$, we solve a binary classification problem:

**Binary SVM for class $c$:**
$$\min_{w_c, b_c, \xi_c} \frac{\lambda}{2} \|w_c\|^2 + \frac{1}{N} \sum_{i=1}^{N} \xi_{i,c}$$

subject to:
$$w_c^T x_i + b_c \geq 1 - \xi_{i,c} \quad \text{if } y_i = c$$
$$w_c^T x_i + b_c \leq -1 + \xi_{i,c} \quad \text{if } y_i \neq c$$
$$\xi_{i,c} \geq 0$$

#### 2.2 Multi-class Formulation

Combining all classes into a single optimization problem using CVXPY:

**Decision Variables:**
- $W \in \mathbb{R}^{C \times d}$ – weight matrix (one row per class)
- $\xi \in \mathbb{R}^{N \times C}$ – slack variables (N samples × C classes)

**Optimization Problem:**
$$\min_{W, \xi} \: C \|W\|_F^2 + \sum_{i=1}^{N} \sum_{j=1}^{C} \xi_{i,j}$$

where $\|W\|_F^2 = \sum_{i,j} W_{i,j}^2$ is the Frobenius norm.

**Constraints (Hinge Loss):**
$$\xi_{i,j} \geq 1 - m_{i,j} \cdot \text{score}_{i,j}$$

where:
- $\text{score}_{i,j} = (X \cdot W^T)_{i,j}$ is the score for sample $i$ and class $j$
- $m_{i,j} = \begin{cases} +1 & \text{if } y_i = j \\ -1 & \text{if } y_i \neq j \end{cases}$ is the margin indicator

#### 2.3 Prediction

**Decision Function:**
$$\text{scores} = X \cdot W^T \in \mathbb{R}^{B \times C}$$

**Class Prediction:**
$$\hat{y} = \arg\max_j \text{scores}_j$$

### Key Properties

- **Convex Optimization**: The problem is quadratic (convex), guaranteeing global optimality
- **Parameters**: $C$ (regularization strength) controls the trade-off between margin and hinge loss
- **Solver**: CVXPY solves using OSQP or SCS algorithms

---

## 3. Quantum Layer

The Quantum Layer is a differentiable quantum circuit implemented using PennyLane that processes features through angle encoding and variational quantum circuits.

### 3.1 Angle Encoding

Input features are encoded as rotation angles on quantum state initialization:

$$|\psi_0\rangle = \prod_{i=1}^{n} R_Y(\theta_i) |0\rangle$$

where:
- $\theta_i \in [0, \pi]$ is the input feature for qubit $i$
- $R_Y(\theta) = \begin{pmatrix} \cos(\theta/2) & -\sin(\theta/2) \\ \sin(\theta/2) & \cos(\theta/2) \end{pmatrix}$ is the Y-rotation gate

### 3.2 Variational Layers

For $L$ variational layers, each layer applies:

**Single-qubit rotations:**
For qubit $i$ in layer $l$:
$$U_l^i(\phi_{l,i}, \gamma_{l,i}) = R_Y(\phi_{l,i}) \cdot R_Z(\gamma_{l,i})$$

where:
- $R_Z(\gamma) = \begin{pmatrix} e^{-i\gamma/2} & 0 \\ 0 & e^{i\gamma/2} \end{pmatrix}$ is the Z-rotation gate
- $\phi_{l,i}, \gamma_{l,i}$ are trainable parameters

**Entangling Operation (Ring CNOT):**
$$\text{CNOT}_{i, (i+1) \bmod n}$$

This creates entanglement in a ring topology connecting each qubit to its neighbor.

### 3.3 Full Circuit

The complete quantum circuit is:

$$|\psi\rangle = \prod_{l=1}^{L} \left( \prod_{i=1}^{n} \text{CNOT}_{i, (i+1) \bmod n} \cdot U_l^i \right) |\psi_0\rangle$$

### 3.4 Measurement

Expectation values of Pauli-Z on each qubit are measured:

$$\langle \psi | Z_i | \psi \rangle \quad \text{for } i = 1, \ldots, n$$

**Output:**
$$\text{quantum\_output} = \begin{pmatrix} \langle Z_1 \rangle \\ \vdots \\ \langle Z_n \rangle \end{pmatrix} \in \mathbb{R}^n$$

where each component is in $[-1, +1]$.

### 3.5 Trainable Parameters

Total number of parameters per circuit:

$$N_{\text{params}} = L \times n \times 2$$

where $L$ is the number of layers and $n$ is the number of qubits.

---

## 4. CNN-Quantum Hybrid Model

Combines CNN backbone with PCA dimensionality reduction and quantum layer.

### 4.1 Architecture: CNN → PCA → Quantum → Classifier

**Step 1: CNN Feature Extraction**
$$f_i = \text{DisasterCNN}(x_i) \in \mathbb{R}^{512}$$

**Step 2: PCA Dimensionality Reduction**
$$f_{\text{reduced}} = W_{\text{pca}} \cdot f_i + b_{\text{pca}} \in \mathbb{R}^{d_{\text{pca}}}$$

where:
- $W_{\text{pca}} \in \mathbb{R}^{d_{\text{pca}} \times 512}$ are the principal components
- $d_{\text{pca}} = n_{\text{qubits}}$ (for angle encoding)

**Step 3: Normalization to $[0, \pi]$**
$$\tilde{f} = \pi \cdot \frac{f_{\text{reduced}} - \min(f_{\text{reduced}})}{\max(f_{\text{reduced}}) - \min(f_{\text{reduced}}) + \epsilon}$$

where $\epsilon$ is a small constant for numerical stability.

**Step 4: Quantum Processing**
$$q_{\text{out}} = \text{QuantumCircuit}(\tilde{f}) \in \mathbb{R}^{d_{\text{pca}}}$$

**Step 5: Final Classification**
$$\text{logits} = W_{\text{clf}} \cdot q_{\text{out}} + b_{\text{clf}} \in \mathbb{R}^C$$

### 4.2 Loss Function

$$L_{\text{hybrid}} = L_{\text{CE}}(\text{logits}, y)$$

where $L_{\text{CE}}$ is the cross-entropy loss.

---

## 5. CNN-SVM Hybrid Model

Combines CNN backbone with Convex SVM head.

### 5.1 Architecture: CNN → SVM

**Step 1: CNN Feature Extraction**
$$f_i = \text{DisasterCNN}(x_i) \in \mathbb{R}^{512}$$

**Step 2: SVM Classification**
$$\text{scores} = W_{\text{svm}} \cdot f_i + b_{\text{svm}} \in \mathbb{R}^C$$

$$\hat{y} = \arg\max_j \text{scores}_j$$

### 5.2 Training Strategy

- **Phase 1**: Train CNN backbone with standard cross-entropy loss
- **Phase 2**: Extract CNN features on training data
- **Phase 3**: Fit SVM head via CVXPY optimization (non-differentiable)

### 5.3 Loss Function (Phase 1)

$$L_{\text{cnn-svm}} = L_{\text{CE}}(\text{logits}, y)$$

The SVM head is trained separately using:
$$L_{\text{svm}} = C \|W_{\text{svm}}\|_F^2 + \sum_{i,j} \xi_{i,j}$$

---

## 6. Full Hybrid Model

Combines CNN backbone with both Quantum and SVM components.

### 6.1 Architecture: CNN → PCA → (Quantum + SVM) → Fusion Classifier

**Step 1-3: Same as CNN-Quantum Hybrid**
$$q_{\text{out}} = \text{QuantumCircuit}(\text{Normalize}(\text{PCA}(\text{DisasterCNN}(x))))$$

**Step 4: SVM Decision Function**
$$\text{svm\_scores} = W_{\text{svm}} \cdot f_i$$

**Step 5: Fusion (Optional)**
$$\text{final\_logits} = W_{\text{clf}} \cdot q_{\text{out}} + \text{svm\_scores}$$

or using ensemble:
$$\text{final\_logits} = \alpha \cdot (W_{\text{clf}} \cdot q_{\text{out}}) + (1-\alpha) \cdot \text{svm\_scores}$$

where $\alpha \in [0, 1]$ is a fusion weight.

### 6.2 Three-Component Output

The model returns:
- $\text{logits} \in \mathbb{R}^C$ – final class predictions
- $\text{cnn\_features} \in \mathbb{R}^{512}$ – CNN feature representation
- $\text{quantum\_features} \in \mathbb{R}^{d_{\text{pca}}}$ – quantum layer output

---

## Loss Functions and Optimization

### Cross-Entropy Loss

$$L_{\text{CE}} = -\frac{1}{B} \sum_{i=1}^{B} \sum_{j=1}^{C} y_{i,j} \log(\hat{y}_{i,j})$$

where:
- $B$ is the batch size
- $y_{i,j}$ is one-hot encoded target
- $\hat{y}_{i,j}$ is the softmax probability

### SVM Loss (Hinge Loss)

$$L_{\text{SVM}} = \frac{C}{2} \|W\|_F^2 + \frac{1}{N} \sum_{i=1}^{N} \sum_{j=1}^{C} \max(0, 1 - m_{i,j} \cdot \text{score}_{i,j})$$

### Optimization

**CNN and Hybrid Models:**
- Optimizer: Adam with learning rate scheduling
- Convergence: gradient-based (backpropagation)

**SVM Model:**
- Optimizer: CVXPY (OSQP/SCS solver)
- Convergence: guaranteed (convex optimization)

---

## Summary Table

| Model | Components | Parameters | Loss | Optimization |
|-------|-----------|-----------|------|--------------|
| **CNN** | 8 ConvBlocks + Linear | ~2.1M | Cross-Entropy | Adam/SGD |
| **Convex SVM** | Linear One-vs-Rest | $C \times d$ | Hinge + L2 | CVXPY |
| **Quantum** | Angle Encoding + Variational Circuit | $L \times n \times 2$ | N/A (feature) | Gradient-based |
| **CNN-Quantum** | CNN + PCA + Quantum + Linear | ~2.6M + quantum | Cross-Entropy | Adam |
| **CNN-SVM** | CNN + SVM | ~2.1M + SVM | Hybrid | Adam + CVXPY |
| **Full Hybrid** | CNN + PCA + Quantum + SVM + Linear | ~2.6M + quantum + SVM | Hybrid | Adam + CVXPY |

---

## Configuration Parameters

Key hyperparameters used in the project:

```
N_QUBITS = 8              # Number of qubits in quantum layer
N_Q_LAYERS = 2            # Number of variational layers
SVM_C = 1.0               # SVM regularization parameter
NUM_CLASSES = 7           # Number of disaster classes
DEVICE = 'cuda' or 'cpu'  # Computation device
DROPOUT = 0.2             # CNN dropout rate
LEARNING_RATE = 1e-3      # Initial learning rate
BATCH_SIZE = 32           # Training batch size
```

---

## References

1. **CNN**: LeCun et al. "Gradient-based learning applied to document recognition" (1998)
2. **SVM**: Cortes & Vapnik "Support vector networks" (1995)
3. **Quantum ML**: Schuld & Killoran "Quantum machine learning in feature Hilbert spaces" (2019)
4. **PennyLane**: Bergholm et al. "PennyLane: Automatic differentiation of hybrid quantum-classical computations" (2018)
5. **CVXPY**: Diamond & Boyd "CVXPY: A Python-embedded modeling language for convex optimization" (2016)
