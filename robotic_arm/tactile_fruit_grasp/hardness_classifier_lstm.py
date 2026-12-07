import os
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
import torch.optim as optim
import matplotlib.pyplot as plt
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay

# ---------------- 数据集 ----------------
class TimeSeriesDataset(Dataset):
    def __init__(self, root_dir, selected_labels=None):
        self.samples = []
        self.labels = []
        self.selected_labels = selected_labels

        for fname in os.listdir(root_dir):
            if fname.endswith(".npy"):
                label = int(fname.split("_")[1])
                if (self.selected_labels is None) or (label in self.selected_labels):
                    arr = np.load(os.path.join(root_dir, fname))[:, :, :2]  # shape (T, 5, 3)
                    self.samples.append(arr.astype(np.float32))
                    self.labels.append(label)

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        return torch.tensor(self.samples[idx]), self.labels[idx]


# ---------------- LSTM/GRU 模型 ----------------
class RNNClassifier(nn.Module):
    def __init__(self, input_size=10, hidden_size=64, num_classes=12, dropout=0.5, bidirectional=True):
        super().__init__()

        self.lstm = nn.LSTM(input_size, hidden_size, num_layers=1,
                            batch_first=True, dropout=0.5, bidirectional=True)
        self.dropout = nn.Dropout(dropout)
        self.bidirectional = bidirectional
        self.fc = nn.Linear(hidden_size*2*(2 if self.bidirectional else 1), num_classes)

    def forward(self, x):
        # x shape: (B, T, 5, 3) -> (B, T, 15)
        B, T, F1, F2 = x.shape
        x = x.view(B, T, F1 * F2)
        out, _ = self.lstm(x)  # (batch, T, hidden*D)
        out = out[:, -1, :]   # 取最后时间步
        # out = self.dropout(out)
        out = self.fc(out)
        return out


# ---------------- 训练/测试 封装 ----------------
class Trainer:
    def __init__(self, model, device="cpu"):
        self.model = model.to(device)
        self.device = device

    def train(self, train_loader, epochs=10, lr=1e-3):
        criterion = nn.CrossEntropyLoss()
        optimizer = optim.Adam(self.model.parameters(), lr=lr)

        self.model.train()
        for epoch in range(epochs):
            total_loss, correct, total = 0, 0, 0
            for x, y in train_loader:
                x, y = x.to(self.device), torch.tensor(y).to(self.device)
                optimizer.zero_grad()
                outputs = self.model(x)
                loss = criterion(outputs, y)
                loss.backward()
                optimizer.step()

                total_loss += loss.item()
                _, predicted = outputs.max(1)
                total += y.size(0)
                correct += predicted.eq(y).sum().item()

            print(f"Epoch {epoch+1}/{epochs} | Loss: {total_loss/len(train_loader):.4f} | Acc: {100*correct/total:.2f}%")

    def evaluate(self, test_loader, label_dict):
        self.model.eval()
        all_preds, all_labels = [], []
        with torch.no_grad():
            for x, y in test_loader:
                x = x.to(self.device)
                outputs = self.model(x)
                _, predicted = outputs.max(1)
                all_preds.extend(predicted.cpu().numpy())
                all_labels.extend(y)

        cm = confusion_matrix(all_labels, all_preds, labels=list(label_dict.keys()))
        disp = ConfusionMatrixDisplay(confusion_matrix=cm,
                                      display_labels=[label_dict[i] for i in label_dict])
        disp.plot(cmap=plt.cm.Blues, xticks_rotation=45)
        plt.show()

    def save_model(self, path="rnn_model.pth"):
        torch.save(self.model.state_dict(), path)

    def load_model(self, path="rnn_model.pth"):
        self.model.load_state_dict(torch.load(path, map_location=self.device))


# ---------------- 使用示例 ----------------
if __name__ == "__main__":
    label_dict = {
        0: "silicone_5", 1: "silicone_10", 2: "silicone_20", 3: "silicone_30",
        4: "silicone_40", 5: "silicone_60", 6: "silicone_80",
        7: "urethane_50", 8: "urethane_60", 9: "urethane_70",
        10: "urethane_80", 11: "urethane_90"
    }

    train_dataset = TimeSeriesDataset("./enhanced/train")
    test_dataset  = TimeSeriesDataset("./enhanced/test")

    train_loader = DataLoader(train_dataset, batch_size=4, shuffle=True)
    test_loader  = DataLoader(test_dataset, batch_size=4, shuffle=False)

    model = RNNClassifier(input_size=10, hidden_size=64, num_classes=len(label_dict), rnn_type="LSTM")
    trainer = Trainer(model, device="cpu")

    trainer.train(train_loader, epochs=50, lr=2e-4)
    trainer.evaluate(test_loader, label_dict)

    trainer.save_model("hardness_detect_model.pth")
    # trainer.load_model("my_gru_model.pth")
