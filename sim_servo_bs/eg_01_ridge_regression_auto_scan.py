import os, sys, joblib
import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import Ridge
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.metrics import r2_score, mean_squared_error

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from sim_servo_bs.data_process import normalize_bs_servo


if __name__ == "__main__":
    # === 数据加载 ===
    # bs_data, servo_data = normalize_bs_servo()
    bs_data, servo_data = normalize_bs_servo('data_servo_bs/blink_eyebrowerect_eyebrowlevel')

    print('bs_data shape:', bs_data.shape)
    print('servo_data shape:', servo_data.shape)

    # === 划分训练 / 测试集 ===
    X_train, X_test, y_train, y_test = train_test_split(
        bs_data, servo_data, test_size=0.2, random_state=42
    )

    # === Ridge 网格搜索 ===
    alphas = np.logspace(-3, -2, 20)  # α从1e-4到1e3，共20个
    # alphas = np.logspace(-2, 0, 20)  # α从1e-4到1e3，共20个

    print("开始网格搜索 alpha ...")
    ridge = Ridge()
    param_grid = {'alpha': alphas}
    grid_search = GridSearchCV(
        ridge,
        param_grid,
        scoring='r2',
        cv=5,
        n_jobs=-1,
        verbose=1
    )
    grid_search.fit(X_train, y_train)

    best_alpha = grid_search.best_params_['alpha']
    print(f"\n✅ 最佳 alpha: {best_alpha:.6f}")
    print(f"交叉验证最优得分 (mean R²): {grid_search.best_score_:.4f}")

    # === 使用最佳 alpha 重新训练模型 ===
    best_ridge = Ridge(alpha=best_alpha)
    best_ridge.fit(X_train, y_train)

    # === 预测与评估 ===
    y_pred = best_ridge.predict(X_test)
    r2 = r2_score(y_test, y_pred, multioutput='uniform_average')
    mse = mean_squared_error(y_test, y_pred, multioutput='uniform_average')

    print(f"\n测试集 平均 R²: {r2:.4f}")
    print(f"测试集 平均 MSE: {mse:.6f}")

    # 各个舵机通道 R²
    r2_each = r2_score(y_test, y_pred, multioutput='raw_values')
    for i, r in enumerate(r2_each):
        print(f"Servo {i+1:02d} R²: {r:.4f}")

    # === 保存模型 ===
    save_path = os.path.join(os.path.dirname(__file__), f"ridge_best_alpha_{best_alpha:.6f}.pkl")
    joblib.dump(best_ridge, save_path)
    print(f"\n💾 模型已保存至: {save_path}")

    # === 可视化部分舵机预测效果 ===
    # servo_idx_to_show = [3, 4, 5]
    servo_idx_to_show = [0, 3, 4]

    plt.figure(figsize=(10, 6))
    for i, idx in enumerate(servo_idx_to_show):
        plt.subplot(len(servo_idx_to_show), 1, i + 1)
        plt.plot(y_test[:100, idx], label=f"True Servo {idx}")
        plt.plot(y_pred[:100, idx], label=f"Pred Servo {idx}", linestyle='--')
        plt.title(f"Servo {idx} Prediction vs True, R²: {r2_each[idx]:.4f}")
        plt.legend()
        plt.tight_layout()
    plt.show()
