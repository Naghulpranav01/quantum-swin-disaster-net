"""
Transformer Feature Extractor for Satellite Disaster Image Classification.
Supports Swin Transformer (default, best for multi-scale satellite imagery),
Vision Transformer (ViT), and DeiT via `timm`.
"""

import torch
import torch.nn as nn
import timm
from .. import config


class DisasterTransformer(nn.Module):
    """
    Pretrained Vision Transformer / Swin Transformer backbone for extracting
    global and multi-scale spatial features from satellite disaster imagery.
    """

    SUPPORTED_BACKBONES = {
        'swin': 'swin_tiny_patch4_window7_224',
        'vit': 'vit_base_patch16_224',
        'deit': 'deit_small_patch16_224',
    }

    def __init__(
        self,
        backbone_name: str = 'swin',
        num_classes: int = config.NUM_CLASSES,
        pretrained: bool = True,
        freeze_backbone: bool = False,
    ):
        super().__init__()
        model_id = self.SUPPORTED_BACKBONES.get(backbone_name, backbone_name)
        self.backbone_name = backbone_name
        self.encoder = timm.create_model(
            model_id,
            pretrained=pretrained,
            num_classes=0,  # return pooled feature vector
        )
        self.feature_dim = self.encoder.num_features

        if freeze_backbone:
            for param in self.encoder.parameters():
                param.requires_grad = False

        self.classifier = nn.Sequential(
            nn.LayerNorm(self.feature_dim),
            nn.Dropout(0.3),
            nn.Linear(self.feature_dim, num_classes),
        )

    def extract_features(self, x: torch.Tensor) -> torch.Tensor:
        """Return pooled transformer feature vector (B, feature_dim)."""
        return self.encoder(x)

    def forward(self, x: torch.Tensor):
        """Return (logits, features)."""
        feats = self.extract_features(x)
        logits = self.classifier(feats)
        return logits, feats
