import pennylane as qml
import torch
import torch.nn as nn
from .. import config

class QuantumLayer(nn.Module):
    """
    Differentiable quantum layer wrapped as a torch.nn.Module.
    Input dimension must equal the number of qubits (angle encoding).
    """
    def __init__(self, n_qubits=config.N_QUBITS, n_layers=config.N_Q_LAYERS):
        super().__init__()
        self.n_qubits = n_qubits
        self.n_layers = n_layers

        dev = qml.device('default.qubit', wires=n_qubits)

        @qml.qnode(dev, interface='torch')
        def circuit(inputs, weights):
            # Angle encoding
            for i in range(n_qubits):
                qml.RY(inputs[i], wires=i)

            # Variational layers
            for l in range(n_layers):
                for i in range(n_qubits):
                    qml.RY(weights[l, i, 0], wires=i)
                    qml.RZ(weights[l, i, 1], wires=i)

                # Entangling ring
                for i in range(n_qubits):
                    qml.CNOT(wires=[i, (i+1) % n_qubits])

            # Measurements – expectation of Z on each qubit
            return [qml.expval(qml.PauliZ(i)) for i in range(n_qubits)]

        # Trainable weights: (n_layers, n_qubits, 2)
        weight_shapes = {"weights": (n_layers, n_qubits, 2)}
        self.qlayer = qml.qnn.TorchLayer(circuit, weight_shapes)

    def forward(self, x):
        """
        x: (B, n_qubits) – already normalized to [0, π] (or any range)
        Returns: (B, n_qubits) quantum features
        """
        return self.qlayer(x)