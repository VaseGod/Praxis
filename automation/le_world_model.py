import torch
import torch.nn as nn
import torch.nn.functional as F

class Encoder(nn.Module):
    """Vision encoder mapping raw RGB frames to abstract latent representations."""
    def __init__(self, embed_dim=256):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(3, 64, kernel_size=4, stride=2, padding=1),
            nn.ReLU(),
            nn.Conv2d(64, 128, kernel_size=4, stride=2, padding=1),
            nn.ReLU(),
            nn.Conv2d(128, embed_dim, kernel_size=4, stride=2, padding=1),
            nn.ReLU(),
            nn.AdaptiveAvgPool2d((1, 1)),
            nn.Flatten()
        )

    def forward(self, x):
        return self.net(x)

class Predictor(nn.Module):
    """Action-conditioned transition model to predict future latent states."""
    def __init__(self, embed_dim=256, action_dim=6, hidden_dim=512):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(embed_dim + action_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, embed_dim)
        )

    def forward(self, state, action):
        x = torch.cat([state, action], dim=-1)
        return self.net(x)

class LeWorldModel(nn.Module):
    """Joint-Embedding Predictive Architecture (JEPA) world model."""
    def __init__(self, embed_dim=256, action_dim=6):
        super().__init__()
        self.encoder = Encoder(embed_dim)
        self.predictor = Predictor(embed_dim, action_dim)
        
        # Target Encoder (EMA updated representation of the real world)
        self.target_encoder = Encoder(embed_dim)
        # Initialize target encoder weights
        for param, target_param in zip(self.encoder.parameters(), self.target_encoder.parameters()):
            target_param.data.copy_(param.data)
            target_param.requires_grad = False
            
    def update_target_encoder(self, momentum=0.996):
        """Exponential Moving Average (EMA) update for target parameters."""
        with torch.no_grad():
            for param, target_param in zip(self.encoder.parameters(), self.target_encoder.parameters()):
                target_param.data.mul_(momentum).add_(param.data * (1. - momentum))

    def forward(self, state_t, action_t):
        """Forward pass predicting the next state representation."""
        z_t = self.encoder(state_t)
        z_t_plus_1_pred = self.predictor(z_t, action_t)
        return z_t_plus_1_pred

    def get_target(self, state_t_plus_1):
        """Retrieve target representation using the EMA encoder."""
        with torch.no_grad():
            return self.target_encoder(state_t_plus_1)
