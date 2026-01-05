import os, sys, joblib
import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.cross_decomposition import PLSRegression
from sklearn.metrics import r2_score, mean_squared_error

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from sim_servo_bs.data_process import normalize_bs_servo


if __name__ == "__main__":
    # === 数据加载 ===
    bs_data, servo_data = normalize_bs_servo()
    print('bs_data shape:', bs_data.shape)
    print('servo_data shape:', servo_data.shape)

    # === 划分训练 / 测试集 ===
    X_train, X_test, y_train, y_test = train_test_split(
        bs_data, servo_data, test_size=0.2, random_state=42
    )

    # === PLS 回归：组件数量可调 ===
    # n_components = 10  # 潜在维度数，建议从 5～20 试
    n_components = 20  # 潜在维度数，建议从 5～20 试

    pls = PLSRegression(n_components=n_components)
    pls.fit(X_train, y_train)

    # === 预测 ===
    y_pred = pls.predict(X_test)

    # === 评估 ===
    r2 = r2_score(y_test, y_pred, multioutput='uniform_average')
    mse = mean_squared_error(y_test, y_pred, multioutput='uniform_average')
    print(f"\nPLS (n_components={n_components})")
    print(f"平均 R²: {r2:.4f}")
    print(f"平均 MSE: {mse:.6f}")

    r2_each = r2_score(y_test, y_pred, multioutput='raw_values')
    for i, r in enumerate(r2_each):
        print(f"Servo {i+1:02d} R²: {r:.4f}")

    # === 可视化若干通道预测 ===
    servo_idx_to_show = [3, 4, 5]
    plt.figure(figsize=(10, 6))
    for i, idx in enumerate(servo_idx_to_show):
        plt.subplot(len(servo_idx_to_show), 1, i + 1)
        plt.plot(y_test[:100, idx], label=f"True Servo {idx}")
        plt.plot(y_pred[:100, idx], label=f"Pred Servo {idx}", linestyle='--')
        plt.title(f"Servo {idx} Prediction vs True, R²: {r2_each[idx]:.4f}")
        plt.legend()
        plt.tight_layout()
    plt.show()

    # === 保存模型 ===
    save_path = os.path.join(os.path.dirname(__file__), f"pls_ncomp_{n_components}.pkl")
    joblib.dump(pls, save_path)
    print(f"\n💾 模型已保存至: {save_path}")


'''
PLS (n_components=20)
平均 R²: 0.7201
平均 MSE: 0.008276
Servo 01 R²: 0.9914
Servo 02 R²: 0.8428
Servo 03 R²: 0.9304
Servo 04 R²: 0.6313
Servo 05 R²: 0.0153
Servo 06 R²: 0.9914
Servo 07 R²: 0.8428
Servo 08 R²: 0.9304
Servo 09 R²: 0.6313
Servo 10 R²: 0.0153
Servo 11 R²: 1.0000
Servo 12 R²: 1.0000
Servo 13 R²: 1.0000
Servo 14 R²: 0.8701
Servo 15 R²: 0.8701
Servo 16 R²: 0.2760
Servo 17 R²: 0.2760
Servo 18 R²: 0.9220
Servo 19 R²: 0.9220
Servo 20 R²: 0.6189
Servo 21 R²: 0.6189
Servo 22 R²: 0.7319
Servo 23 R²: 0.7319
Servo 24 R²: 0.6712
Servo 25 R²: 0.6712
'''