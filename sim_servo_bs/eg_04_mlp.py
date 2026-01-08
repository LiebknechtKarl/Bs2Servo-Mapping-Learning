import torch
import torch.nn as nn
import torch.optim as optim
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_squared_error
import numpy as np
import matplotlib.pyplot as plt
import torch.nn.functional as F

import sys, os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from sim_servo_bs.data_process import normalize_bs_servo
import matplotlib.pyplot as plt
import io
from PIL import Image

# ====== TensorBoard ======
from torch.utils.tensorboard import SummaryWriter   # NEW
writer = SummaryWriter(log_dir="logs/mlp_servo")    # NEW


# ====== 定义简单的 MLP 模型 ======
class MLP(nn.Module):
    def __init__(self, input_dim=61, output_dim=25, hidden_dims=[64, 32]):
        super().__init__()
        layers = []
        dims = [input_dim] + hidden_dims
        for i in range(len(dims) - 1):
            layers.append(nn.Linear(dims[i], dims[i + 1]))
            layers.append(nn.ReLU())
            layers.append(nn.Dropout(0.2))

        layers.append(nn.Linear(dims[-1], output_dim))
        layers.append(nn.Sigmoid())
        self.model = nn.Sequential(*layers)

    def forward(self, x):
        return self.model(x)


if __name__ == "__main__":
    # === 加载数据 ===
    bs_data, servo_data = normalize_bs_servo('data_servo_bs/lefteyebrow')

    Target_Dim = servo_data.shape[1]
    print('bs_data shape:', bs_data.shape)
    print('servo_data shape:', servo_data.shape)

    X_train, X_test, y_train, y_test = train_test_split(
        bs_data, servo_data, test_size=0.2, random_state=42
    )

    X_train = torch.tensor(X_train, dtype=torch.float32)
    y_train = torch.tensor(y_train, dtype=torch.float32)
    X_test = torch.tensor(X_test, dtype=torch.float32)
    y_test = torch.tensor(y_test, dtype=torch.float32)

    # === 模型 ===
    model = MLP(input_dim=61, output_dim=Target_Dim)
    optimizer = optim.Adam(model.parameters(), lr=1e-3)
    criterion = nn.MSELoss()

    n_epochs = 15000
    # n_epochs = 150

    losses = []

    for epoch in range(n_epochs):
        model.train()
        optimizer.zero_grad()
        y_pred = model(X_train)
        loss = criterion(y_pred, y_train)
        loss.backward()
        optimizer.step()

        losses.append(loss.item())

        # === 写入 TensorBoard ===
        writer.add_scalar("Loss/train", loss.item(), epoch)   # NEW

        if (epoch + 1) % 100 == 0:
            print(f"Epoch [{epoch+1}/{n_epochs}] Loss: {loss.item():.6f}")

        channel_loss = F.mse_loss(y_pred, y_train, reduction='none').mean(dim=(0))
        for ch, v in enumerate(channel_loss):
            # writer.add_scalar(f"{args.dlmodel}Train/ChannelLoss/{ch}", v.item(), epoch)
            writer.add_scalar(f"Train/ChannelLoss/{ch}", v.item(), epoch)





    # === 测试 ===
    model.eval()
    with torch.no_grad():
        y_pred_test = model(X_test).numpy()
        y_test_np = y_test.numpy()

    r2 = r2_score(y_test_np, y_pred_test, multioutput='uniform_average')
    mse = mean_squared_error(y_test_np, y_pred_test, multioutput='uniform_average')

    print(f"\n平均 R²: {r2:.4f}")
    print(f"平均 MSE: {mse:.6f}")

    # # === 指标写入 TensorBoard ===
    # writer.add_scalar("Metric/R2_mean", r2)      # NEW
    # writer.add_scalar("Metric/MSE_mean", mse)    # NEW

    # # 各通道 R²   # === R² 各通道柱状图写入 TensorBoard ===
    r2_each = r2_score(y_test_np, y_pred_test, multioutput='raw_values')
    # for i, r in enumerate(r2_each):
    #     print(f"Servo {i:02d} R²: {r:.4f}")
    #     writer.add_scalar(f"R2/Servo_{i:02d}", r)   # NEW

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.bar(np.arange(len(r2_each)), r2_each)
    ax.set_xlabel("Servo Index")
    ax.set_ylabel("R² Score")
    ax.set_title("R² per Servo Channel")
    ax.set_ylim([-1, 1])  # R² 可能为负，给个合适范围

    # 将图像写入 TensorBoard
    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    image = Image.open(buf)
    image = np.array(image)

    writer.add_image("R2/All_Servos_BarChart", image, dataformats='HWC')  # NEW
    plt.close(fig)


    # === 保存模型 ===
    torch.save(model.state_dict(), "mlp_servo_model.pth")
    print("模型已保存：mlp_servo_model.pth")

    # 关闭 TensorBoard writer
    writer.close()
