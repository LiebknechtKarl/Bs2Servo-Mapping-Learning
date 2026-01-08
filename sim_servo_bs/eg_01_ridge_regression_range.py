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
    bs_data, servo_data = normalize_bs_servo()
    print('bs_data shape:', bs_data.shape)
    print('servo_data shape:', servo_data.shape)

    # === 划分训练 / 测试集 ===
    X_train, X_test, y_train, y_test = train_test_split(
        bs_data, servo_data, test_size=0.2, random_state=42
    )

    # === Ridge 网格搜索 ===
    alphas = np.logspace(-4, 3, 20)  # α从1e-4到1e3，共20个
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

    # 取所有 α
    alphas = grid_search.cv_results_['param_alpha'].data.astype(float)

    # 交叉验证的 R²（sklearn 默认返回 R²）
    mean_test_r2 = grid_search.cv_results_['mean_test_score']

    # 用 R² 转换为 loss（越低越好）
    # MSE ≈ var(y) * (1 - R²) —— 简单近似
    y_var = np.var(y_train, axis=0).mean()
    mse_est = y_var * (1 - mean_test_r2)

    # --------- 绘图 ----------
    plt.figure(figsize=(8,5))
    plt.plot(alphas, mse_est, marker='o')
    plt.xscale('log')
    plt.xlabel("Alpha (log scale)")
    plt.ylabel("Estimated MSE Loss")
    plt.title("Ridge Cross-Validation Loss vs Alpha")
    plt.grid(True)
    plt.show()