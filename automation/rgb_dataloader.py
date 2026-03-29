import os
import glob
import torch
import numpy as np
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms
from PIL import Image

class PureRGBRoboticsDataset(Dataset):
    """
    Custom PyTorch Dataset for MolmoBot deployment optimization.
    Restricts inputs exclusively to RGB streams (abandoning depth/proprioception)
    to force the LeWorldModel to build completely robust visual representations
    ideal for zero-shot sim-to-real on diverse hardware (Franka, Ridgeback).
    """
    def __init__(self, data_dir: str, seq_len: int = 2, transform=None):
        self.data_dir = data_dir
        self.seq_len = seq_len
        self.episodes = glob.glob(os.path.join(data_dir, "episode_*"))
        
        if not transform:
            # Standard augmentation to close the sim-to-real gap
            self.transform = transforms.Compose([
                transforms.Resize((224, 224)),
                transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2, hue=0.1),
                transforms.ToTensor(),
                transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
            ])
        else:
            self.transform = transform

        self.samples = self._build_index()

    def _build_index(self):
        samples = []
        for ep_path in self.episodes:
            frames = sorted(glob.glob(os.path.join(ep_path, "frame_*.jpg")))
            actions = np.load(os.path.join(ep_path, "actions.npy"))
            # Pair (obs_t, action_t, obs_t+1)
            for i in range(len(frames) - 1):
                samples.append({
                    "frame_t": frames[i],
                    "frame_next": frames[i+1],
                    "action": actions[i]
                })
        return samples

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        sample = self.samples[idx]
        
        img_t = Image.open(sample["frame_t"]).convert("RGB")
        img_next = Image.open(sample["frame_next"]).convert("RGB")
        
        if self.transform:
            img_t = self.transform(img_t)
            img_next = self.transform(img_next)
            
        action = torch.tensor(sample["action"], dtype=torch.float32)
        
        # Return state_t, action_t, state_t+1
        return img_t, action, img_next

def get_rgb_loaders(data_dir: str, batch_size: int = 32):
    """Returns specialized dataloaders for the JEPA training loop."""
    dataset = PureRGBRoboticsDataset(data_dir=data_dir)
    
    # Normally we do train/val split here. For now returning full
    loader = DataLoader(
        dataset,
        batch_size=batch_size,
        shuffle=True,
        num_workers=4,
        pin_memory=True
    )
    return loader

if __name__ == "__main__":
    # Test the loader if data exists
    if os.path.exists("data/simulated"):
        loader = get_rgb_loaders("data/simulated", batch_size=4)
        for obs_t, act_t, obs_next in loader:
            print(f"obs_t shape: {obs_t.shape}, act_t shape: {act_t.shape}")
            break
