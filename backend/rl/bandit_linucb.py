import numpy as np
from dataclasses import dataclass

@dataclass
class LinArm:
    A: np.ndarray
    b: np.ndarray

class LinUCB:
    def __init__(self, d: int, n_arms: int = 5, alpha: float = 1.0):
        self.d = d
        self.n_arms = n_arms
        self.alpha = alpha
        self.arms = [LinArm(A=np.eye(d), b=np.zeros((d,1))) for _ in range(n_arms)]

    def select(self, x: np.ndarray) -> int:
        x = x.reshape(-1,1)
        ucbs = []
        for arm in self.arms:
            A_inv = np.linalg.inv(arm.A)
            theta_hat = A_inv @ arm.b
            mu = float((theta_hat.T @ x))
            s = float(np.sqrt(x.T @ A_inv @ x))
            ucbs.append(mu + self.alpha * s)
        return int(np.argmax(ucbs))

    def update(self, arm_index: int, x: np.ndarray, reward: float):
        arm = self.arms[arm_index]
        x = x.reshape(-1,1)
        arm.A += x @ x.T
        arm.b += reward * x
