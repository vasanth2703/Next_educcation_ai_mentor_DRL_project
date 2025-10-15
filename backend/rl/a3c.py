import torch
import torch.nn as nn
import torch.optim as optim
from dataclasses import dataclass
import numpy as np

class PolicyNet(nn.Module):
    def __init__(self, obs_dim: int, n_actions: int):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(obs_dim, 64), nn.ReLU(),
            nn.Linear(64, 64), nn.ReLU()
        )
        self.pi = nn.Linear(64, n_actions)
        self.v = nn.Linear(64, 1)

    def forward(self, x):
        z = self.net(x)
        return self.pi(z), self.v(z)

@dataclass
class A3CConfig:
    gamma: float = 0.99
    lr: float = 1e-3
    n_actions: int = 5

class A3CAgent:
    def __init__(self, obs_dim: int, config: A3CConfig = A3CConfig()):
        self.config = config
        self.model = PolicyNet(obs_dim, config.n_actions)
        self.opt = optim.Adam(self.model.parameters(), lr=config.lr)

    def act(self, obs: np.ndarray) -> int:
        with torch.no_grad():
            logits, _ = self.model(torch.tensor(obs, dtype=torch.float32).unsqueeze(0))
            probs = torch.softmax(logits, dim=-1).squeeze(0).numpy()
        return int(np.random.choice(len(probs), p=probs))

    def learn_batch(self, obs_arr, action_arr, reward_arr):
        obs = torch.tensor(np.array(obs_arr), dtype=torch.float32)
        actions = torch.tensor(action_arr, dtype=torch.int64)
        rewards = torch.tensor(reward_arr, dtype=torch.float32)

        logits, values = self.model(obs)
        logp = torch.log_softmax(logits, dim=-1)
        picked_logp = logp[range(len(actions)), actions]
        returns = torch.flip(torch.cumsum(torch.flip(rewards, dims=[0]), dim=0), dims=[0])
        advantages = returns - values.squeeze(-1).detach()

        policy_loss = -(picked_logp * advantages).mean()
        value_loss = (returns - values.squeeze(-1)).pow(2).mean() * 0.5
        entropy = -(torch.softmax(logits, dim=-1) * torch.log_softmax(logits, dim=-1)).sum(dim=-1).mean()
        loss = policy_loss + value_loss - 0.01 * entropy

        self.opt.zero_grad()
        loss.backward()
        self.opt.step()
