import torch
import torch.nn.functional as F

def jepa_loss(pred_z, target_z):
    """
    Computes the L2 distance between predicted latent states and true target states.
    In JEPA, we predict representations, not pixels.
    """
    # Normalize representations prevents magnitude explosion
    pred_z = F.normalize(pred_z, dim=-1)
    target_z = F.normalize(target_z, dim=-1)
    
    # L2 Loss (MSE)
    return F.mse_loss(pred_z, target_z)

def sig_reg_loss(state_reps, target_reps, eps=1e-4):
    """
    Signal Regularization (SIGReg) function.
    Prevents informational collapse in joint-embedding architectures by maximizing
    the variance of the representations across the batch dimension.
    """
    std_state = torch.sqrt(state_reps.var(dim=0) + eps)
    std_target = torch.sqrt(target_reps.var(dim=0) + eps)
    
    # Hinge loss on standard deviation to ensure representations remain diverse
    # Target standard deviation of 1
    loss_std = torch.mean(F.relu(1 - std_state)) + torch.mean(F.relu(1 - std_target))
    return loss_std

class JEPALossTrainer:
    def __init__(self, model, optimizer, sigreg_weight=1.0):
        self.model = model
        self.optimizer = optimizer
        self.sigreg_weight = sigreg_weight

    def train_step(self, obs_t, action_t, obs_t_plus_1):
        self.model.train()
        self.optimizer.zero_grad()
        
        # 1. Forward pass to get online encoder representations and predictions
        z_t = self.model.encoder(obs_t)
        pred_z = self.model.predictor(z_t, action_t)
        
        # 2. Get target representations using the momentum encoder
        with torch.no_grad():
            target_z = self.model.get_target(obs_t_plus_1)
            
        # 3. Compute base JEPA representation loss
        l_jepa = jepa_loss(pred_z, target_z)
        
        # 4. Compute Signal Regularization to prevent collapse
        l_sigreg = sig_reg_loss(pred_z, target_z)
        
        # 5. Total composite loss
        total_loss = l_jepa + (self.sigreg_weight * l_sigreg)
        
        total_loss.backward()
        self.optimizer.step()
        
        # 6. Step momentum encoder
        self.model.update_target_encoder()
        
        return {
            "loss_total": total_loss.item(),
            "loss_jepa": l_jepa.item(),
            "loss_sigreg": l_sigreg.item()
        }

if __name__ == "__main__":
    from le_world_model import LeWorldModel
    
    # Simple synthetic batch for testing the loss
    bs, ch, h, w = 16, 3, 64, 64
    obs_t = torch.randn(bs, ch, h, w)
    obs_t_plus_1 = torch.randn(bs, ch, h, w)
    action_t = torch.randn(bs, 6)
    
    model = LeWorldModel()
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
    trainer = JEPALossTrainer(model, optimizer)
    
    metrics = trainer.train_step(obs_t, action_t, obs_t_plus_1)
    print(f"Train Step Metrics: {metrics}")
