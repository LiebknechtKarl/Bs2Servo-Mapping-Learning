import os, sys, joblib
import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score, mean_squared_error

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from sim_servo_bs.data_process import normalize_bs_servo


if __name__ == "__main__":
    # === 数据加载 ===
    bs_data, servo_data = normalize_bs_servo()
    # servo_data = servo_data[:,3:5]  # 确保 servo_data 是二维的
    print('bs_data shape:', bs_data.shape)
    print('servo_data shape:', servo_data.shape)

    # === 划分训练 / 测试集 ===
    X_train, X_test, y_train, y_test = train_test_split(
        bs_data, servo_data, test_size=0.2, random_state=42
    )

    # === 随机森林参数网格 ===
    param_grid = {
        'n_estimators': [100, 200, 400],
        'max_depth': [10, 20, None],
        'min_samples_split': [2, 5],
        'min_samples_leaf': [1, 2]
    }

    rf = RandomForestRegressor(random_state=42, n_jobs=-1)

    print("开始网格搜索最佳参数...")
    grid_search = GridSearchCV(
        rf,
        param_grid,
        scoring='r2',
        cv=3,
        n_jobs=-1,
        verbose=2
    )
    grid_search.fit(X_train, y_train)

    best_params = grid_search.best_params_
    print(f"\n✅ 最佳参数: {best_params}")
    print(f"交叉验证最优得分 (mean R²): {grid_search.best_score_:.4f}")

    # === 使用最佳参数训练最终模型 ===
    best_rf = RandomForestRegressor(**best_params, random_state=42, n_jobs=-1)
    best_rf.fit(X_train, y_train)

    # === 预测与评估 ===
    y_pred = best_rf.predict(X_test)

    r2 = r2_score(y_test, y_pred, multioutput='uniform_average')
    mse = mean_squared_error(y_test, y_pred, multioutput='uniform_average')

    print(f"\n测试集 平均 R²: {r2:.4f}")
    print(f"测试集 平均 MSE: {mse:.6f}")

    # 各个舵机通道 R²
    r2_each = r2_score(y_test, y_pred, multioutput='raw_values')
    for i, r in enumerate(r2_each):
        print(f"Servo {i:02d} R²: {r:.4f}")

    # === 保存模型 ===
    save_path = os.path.join(os.path.dirname(__file__), f"rf_multioutput_best.pkl")
    joblib.dump(best_rf, save_path)
    print(f"\n💾 模型已保存至: {save_path}")

    # === 可视化部分舵机的预测效果 ===
    servo_idx_to_show = [3, 4, 5]
    # servo_idx_to_show = [0, 1]  # 由于这里只预测了两个舵机

    plt.figure(figsize=(10, 6))
    for i, idx in enumerate(servo_idx_to_show):
        plt.subplot(len(servo_idx_to_show), 1, i + 1)
        plt.plot(y_test[:100, idx], label=f"True Servo {idx}")
        plt.plot(y_pred[:100, idx], label=f"Pred Servo {idx}", linestyle='--')
        plt.title(f"Servo {idx} Prediction vs True, R²: {r2_each[idx]:.4f}")
        plt.legend()
        plt.tight_layout()
    plt.show()
