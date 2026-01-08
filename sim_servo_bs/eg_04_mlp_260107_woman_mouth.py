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
# ========== TensorBoard 图像写入工具 ==========
def add_plt_figure_to_tensorboard(fig, tag, step):
    writer.add_figure(tag, fig, global_step=step)
    plt.close(fig)  # 避免内存泄漏


if __name__ == "__main__":

    servo_name = [
        'left_blink', 'left_eye_erect', 'left_eye_level', 'left_eyebrow_erect',"left_eyebrow_level",
        'right_blink', 'right_eye_erect', 'right_eye_level', 'right_eyebrow_erect',"right_eyebrow_level",
        'head_dian', 'head_yao', 'head_bai',
        'mouthUpperUpLeft', 'mouthUpperUpRight', 'mouthLowerDownLeft', 'mouthLowerDownRight',
        'mouthCornerUpLeft', 'mouthCornerUpRight', 'mouthCornerDownLeft', 'mouthCornerDownRight',
        'jawFrontLeft', 'jawFrontRight', 'jawBackLeft', 'jawBackRight'
    ]


    # === 加载数据 ===
    # bs_data, servo_data = normalize_bs_servo('data_servo_bs/lefteyebrow')
    # bs_data, servo_data = normalize_bs_servo('data_servo_bs/woman_lefteyebrow')
    bs_data, servo_data = normalize_bs_servo('/home/imillm/Desktop/IEL/demo_67_servo_pic_collect/data_collect_01/data_servo_bs/V3G02_260105')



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
        # y_pred_test = model(X_test).numpy()
        # y_test_np = y_test.numpy()
        y_pred = model(X_test).numpy()
        y_test = y_test.numpy()
    # === 评估 ===
    r2 = r2_score(y_test, y_pred, multioutput='uniform_average')  # 平均R²
    mse = mean_squared_error(y_test, y_pred, multioutput='uniform_average')  # 平均MSE
    # print('alpha={}'.format(alpha_value))
    print(f"平均 R²: {r2:.4f}")
    print(f"平均 MSE: {mse:.6f}")

    # 各个舵机通道的 R²
    r2_each = r2_score(y_test, y_pred, multioutput='raw_values')
    for i, r in enumerate(r2_each):
        print(f"Servo {i+1:02d} R²: {r:.4f}")

    # # === 保存模型 ===

    # 绘制柱状图
    servo_ids = np.arange(1, len(r2_each)+1)

    # plt.figure(figsize=(10,5))
    fig1 = plt.figure(figsize=(10,5))
    plt.bar(servo_ids, r2_each, color='skyblue')
    plt.xticks(servo_ids, [f'{i}' for i in servo_name], rotation=45)
    plt.ylabel('R² Score')
    plt.ylim(0,1)
    plt.title('R² Score for Each Servo')
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()
    plt.show()
    add_plt_figure_to_tensorboard(fig1, f"/R2_BarChart", epoch)


    ############################################# 箱形图
    # 计算每个通道的误差
    errors = y_test - y_pred  # shape: (num_samples, num_servos)

    # 绘制箱形图
    # plt.figure(figsize=(12,6))
    fig2 = plt.figure(figsize=(12,6))
    # plt.boxplot(errors, labels=[f'Servo {i+1:02d}' for i in range(errors.shape[1])])
    # plt.boxplot(errors, labels=[f'Servo {servo_name[i]}' for i in range(errors.shape[1])])
    plt.boxplot(errors, labels=[f'{servo_name[i]}' for i in range(errors.shape[1])])


    plt.xticks(rotation=45)
    plt.ylabel('Prediction Error (y_test - y_pred)')
    plt.title('Boxplot of Prediction Errors for Each Servo')
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()
    plt.show()
    # 写入 TensorBoard
    add_plt_figure_to_tensorboard(fig2, f"/Error_Boxplot", epoch)


    # === 可视化某几个通道的预测情况 ===
    # servo_idx_to_show = [0, 5, 10]  # 选几个舵机维度看看
    # servo_idx_to_show = [3, 4, 5]  # 选几个舵机维度看看
    # servo_idx_to_show = [0, 1, 2]  # 选几个舵机维度看看
    # servo_idx_to_show = [0, 3, 4]  # 选几个舵机维度看看
    servo_idx_to_show = [19, 21, 23]  # 选几个舵机维度看看


    # plt.figure(figsize=(10, 6))
    fig3 = plt.figure(figsize=(10, 6))
    for i, idx in enumerate(servo_idx_to_show):
        plt.subplot(len(servo_idx_to_show), 1, i+1)
        plt.plot(y_test[:100, idx], label=f"True Servo {idx}")
        plt.plot(y_pred[:100, idx], label=f"Pred Servo {idx}", linestyle='--')

        plt.title(f"Servo {idx} Prediction vs True, R²: {r2_each[idx]:.4f}")

        plt.legend()
        plt.tight_layout()
    plt.show()
    # 写入 TensorBoard
    add_plt_figure_to_tensorboard(fig3, f"/Servo_Prediction_Curves", epoch)

    # === 保存模型 ===
    torch.save(model.state_dict(), "mlp_servo_model.pth")
    print("模型已保存：mlp_servo_model.pth")

    # 关闭 TensorBoard writer
    writer.close()
