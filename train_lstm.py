# train_lstm.py

import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset
import numpy as np

# input = 6 IMU * 2腿 + 2个足底压力 = 14维
# output = 4个电机控制值

# define
class LSTMModel(nn.Module):
    def __init__(self, input_size=14, hidden_size=64, output_size=4):
        super().__init__()
        self.lstm = nn.LSTM(input_size, hidden_size, batch_first=True)
        self.fc = nn.Linear(hidden_size, output_size)

    def forward(self, x):
        out, _ = self.lstm(x)
        return self.fc(out[:, -1, :])  # 取最后一帧输出

# load
def generate_fake_data(num_samples=1000, time_steps=50):
    X = np.random.rand(num_samples, time_steps, 14).astype(np.float32)
    y = np.random.rand(num_samples, 4).astype(np.float32)  
    return torch.tensor(X), torch.tensor(y)

# train
def train():
    X, y = generate_fake_data()
    dataset = TensorDataset(X, y)
    loader = DataLoader(dataset, batch_size=32, shuffle=True)

    model = LSTMModel()
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
    loss_fn = nn.MSELoss()

    for epoch in range(20):
        total_loss = 0
        for xb, yb in loader:
            pred = model(xb)
            loss = loss_fn(pred, yb)
            loss.backward()
            optimizer.step()
            optimizer.zero_grad()
            total_loss += loss.item()
        print(f"Epoch {epoch+1}, Loss: {total_loss:.4f}")

    torch.save(model.state_dict(), "lstm_model.pt")
    print("模型保存为 lstm_model.pt")

if __name__ == "__main__":
    train()
