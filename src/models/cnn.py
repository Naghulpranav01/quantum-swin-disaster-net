import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.nn import init
import torchvision.models as models
from .. import config

class ConvBlock(nn.Module):
    """Conv2d → BN → Activation → (optional) Dropout"""
    def __init__(self, in_ch, out_ch, kernel=3, stride=1, padding=1,
                 act='relu', dropout=0.0):
        super().__init__()
        self.conv = nn.Conv2d(in_ch, out_ch, kernel, stride, padding, bias=False)
        self.bn   = nn.BatchNorm2d(out_ch)
        self.act  = nn.ReLU(inplace=True) if act == 'relu' else nn.GELU()
        self.drop = nn.Dropout2d(p=dropout) if dropout>0 else nn.Identity()
        self._init_weights()

    def _init_weights(self):
        init.kaiming_normal_(self.conv.weight, mode='fan_out', nonlinearity='relu')

    def forward(self, x):
        return self.drop(self.act(self.bn(self.conv(x))))

class DisasterCNN(nn.Module):
    """
    A high‑capacity yet lightweight CNN (≈2.1 M parameters) that can be
    used as a standalone baseline or as a feature extractor for the
    convex / quantum heads.
    """
    def __init__(self, num_classes=config.NUM_CLASSES, dropout=0.2):
        super().__init__()
        self.features = nn.Sequential(
            ConvBlock(3, 64, dropout=dropout),
            ConvBlock(64, 128, dropout=dropout),
            nn.MaxPool2d(2),
            ConvBlock(128, 256, dropout=dropout),
            ConvBlock(256, 256, dropout=dropout),
            nn.MaxPool2d(2),
            ConvBlock(256, 512, dropout=dropout),
            ConvBlock(512, 512, dropout=dropout),
            nn.AdaptiveAvgPool2d((1,1)),          # Global Average Pooling
        )
        self.classifier = nn.Linear(512, num_classes)

    def forward(self, x):
        # x: (B, 3, H, W)
        feat = self.features(x)                # (B, 512, 1, 1)
        feat = feat.view(feat.size(0), -1)      # (B, 512)
        logits = self.classifier(feat)         # (B, C)
        return logits, feat                    # return both for downstream heads