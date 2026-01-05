from sklearn.linear_model import Ridge
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_squared_error
import numpy as np
import matplotlib.pyplot as plt
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from sim_servo_bs.data_process import normalize_bs_servo
import os, sys, joblib


if __name__ == "__main__":

    from torch.utils.tensorboard import SummaryWriter
    writer = SummaryWriter("logs/ridge_servo")



    # 系数惩罚超参数设置
    # alpha_value = 0
    alpha_value = 0.01


    # === 数据加载 ===
    # bs_data, servo_data = normalize_bs_servo()
    # bs_data, servo_data = normalize_bs_servo('data_servo_bs/blink_eyebrowerect_eyebrowlevel')
    bs_data, servo_data = normalize_bs_servo('data_servo_bs/lefteyebrow')

    print('bs_data shape:', bs_data.shape)
    print('servo_data shape:', servo_data.shape)
    servo_name = [
        'left_blink', 'left_eye_erect', 'left_eye_level', 'left_eyebrow_erect',"left_eyebrow_level",
        'right_blink', 'right_eye_erect', 'right_eye_level', 'right_eyebrow_erect',"right_eyebrow_level",
        'head_dian', 'head_yao', 'head_bai',
        'mouthUpperUpLeft', 'mouthUpperUpRight', 'mouthLowerDownLeft', 'mouthLowerDownRight',
        'mouthCornerUpLeft', 'mouthCornerUpRight', 'mouthCornerDownLeft', 'mouthCornerDownRight',
        'jawFrontLeft', 'jawFrontRight', 'jawBackLeft', 'jawBackRight'
    ]
    # servo_data.shape      (2700, 25)
    # 


    # head = [head[0], 0.5, 0.5, head[3], head[4], 
    #         head[5],0.5, 0.5, head[8], head[9],
    #           0.5, 0.5, 0.5]  # 固定头部不动
    # mouth = [0.76, 0.76, 0.2, 0.2, 0.23, 0.23, 0.5, 0.5, 0.01, 0.01, 0.5, 0.5]  # 固定嘴部不动
    # all_servos = head_list + mouth_list
    # 
    # servo_data = servo_data[:, [0, 3, 4, 5, 8, 9]]
    # servo_name = [x for idx, x in enumerate(servo_name) if idx in {0,3,4,5,8,9}]

    # === 划分训练 / 测试集 ===
    X_train, X_test, y_train, y_test = train_test_split(
        bs_data, servo_data, test_size=0.2, random_state=42
    )

    # === Ridge 多输出回归 ===
    ridge = Ridge(alpha=alpha_value)
    ridge.fit(X_train, y_train)

    # === 预测 ===
    y_pred = ridge.predict(X_test)

    # === 评估 ===
    r2 = r2_score(y_test, y_pred, multioutput='uniform_average')  # 平均R²
    mse = mean_squared_error(y_test, y_pred, multioutput='uniform_average')  # 平均MSE
    print('alpha={}'.format(alpha_value))
    print(f"平均 R²: {r2:.4f}")
    print(f"平均 MSE: {mse:.6f}")

    # 各个舵机通道的 R²
    r2_each = r2_score(y_test, y_pred, multioutput='raw_values')
    for i, r in enumerate(r2_each):
        print(f"Servo {i+1:02d} R²: {r:.4f}")

    # === 保存模型 ===
    save_path = os.path.join(os.path.dirname(__file__), f"ridge_best_alpha.pkl")
    joblib.dump(ridge, save_path)
    print(f"\n💾 模型已保存至: {save_path}")





    # # 假设 y_test, y_pred 已经有值
    # # 计算各通道 R²

    # # 绘制柱状图
    servo_ids = np.arange(1, len(r2_each)+1)
    # # servo_ids = [1,4,5]


    # plt.figure(figsize=(10,5))
    # plt.bar(servo_ids, r2_each, color='skyblue')
    # plt.xticks(servo_ids, [f'{i}' for i in servo_name], rotation=45)
    # plt.ylabel('R² Score')
    # plt.ylim(0,1)
    # plt.title('R² Score for Each Servo')
    # plt.grid(axis='y', linestyle='--', alpha=0.7)
    # plt.tight_layout()
    # plt.show()


    # ######################## R² 柱状图写入 TensorBoard ########################
    import io
    from PIL import Image

    fig, ax = plt.subplots(figsize=(10,5))
    ax.bar(servo_ids, r2_each)
    ax.set_xticks(servo_ids)
    ax.set_xticklabels([f'{servo_name[i]}' for i in range(len(r2_each))], rotation=45)
    ax.set_ylabel('R² Score')
    ax.set_ylim(-1, 1)
    ax.set_title('R² Score for Each Servo')
    ax.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()

    # 写入 TensorBoard
    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    image = Image.open(buf)
    writer.add_image("R2/All_Servo_R2_BarChart", np.array(image), dataformats='HWC')
    plt.close(fig)




    ############################################# 箱形图
    # 计算每个通道的误差
    errors = y_test - y_pred  # shape: (num_samples, num_servos)

    # # 绘制箱形图
    # plt.figure(figsize=(12,6))
    # # plt.boxplot(errors, labels=[f'Servo {i+1:02d}' for i in range(errors.shape[1])])
    # # plt.boxplot(errors, labels=[f'Servo {servo_name[i]}' for i in range(errors.shape[1])])
    # plt.boxplot(errors, labels=[f'{servo_name[i]}' for i in range(errors.shape[1])])


    # plt.xticks(rotation=45)
    # plt.ylabel('Prediction Error (y_test - y_pred)')
    # plt.title('Boxplot of Prediction Errors for Each Servo')
    # plt.grid(axis='y', linestyle='--', alpha=0.7)
    # plt.tight_layout()
    # plt.show()

    ######################## 误差箱形图写入 TensorBoard ########################
    fig, ax = plt.subplots(figsize=(12,6))
    ax.boxplot(errors, labels=[servo_name[i] for i in range(errors.shape[1])])
    ax.set_xticklabels(servo_name, rotation=45)
    ax.set_ylabel('Prediction Error (y_test - y_pred)')
    ax.set_title('Boxplot of Prediction Errors for Each Servo')
    ax.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()

    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    image = Image.open(buf)
    writer.add_image("Error/Servo_Error_Boxplot", np.array(image), dataformats='HWC')
    plt.close(fig)





    # === 可视化某几个通道的预测情况 ===
    # servo_idx_to_show = [0, 5, 10]  # 选几个舵机维度看看
    # servo_idx_to_show = [3, 4, 5]  # 选几个舵机维度看看
    # servo_idx_to_show = [0, 1, 2]  # 选几个舵机维度看看
    servo_idx_to_show = [0, 3, 4]  # 选几个舵机维度看看
    # servo_idx_to_show = range(len(servo_name))  # 选几个舵机维度看看

    # plt.figure(figsize=(10, 6))
    # for i, idx in enumerate(servo_idx_to_show):
    #     plt.subplot(len(servo_idx_to_show), 1, i+1)
    #     plt.plot(y_test[:100, idx], label=f"True Servo {idx}")
    #     plt.plot(y_pred[:100, idx], label=f"Pred Servo {idx}", linestyle='--')

    #     plt.title(f"Servo {idx} Prediction vs True, R²: {r2_each[idx]:.4f}")

    #     plt.legend()
    #     plt.tight_layout()
    # plt.show()


    ######################## 预测 vs GT 写入 TensorBoard ########################
    fig, axs = plt.subplots(len(servo_idx_to_show), 1, figsize=(10, 6))

    for i, idx in enumerate(servo_idx_to_show):
        axs[i].plot(y_test[:100, idx], label=f"True Servo {idx}")
        axs[i].plot(y_pred[:100, idx], label=f"Pred Servo {idx}", linestyle='--')
        axs[i].set_title(f"Servo {idx} Prediction vs True, R²: {r2_each[idx]:.4f}")
        axs[i].legend()

    plt.tight_layout()

    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    image = Image.open(buf)
    writer.add_image("Prediction/Selected_Servo_Pred_vs_True", np.array(image), dataformats='HWC')
    plt.close(fig)


    writer.close()




'''
平均 R²:衡量整体拟合优度。
    R²=1:完美拟合；
    R²=0:与均值预测相当；
    R²<0:比均值预测更差。

平均 MSE:误差越小越好。
Servo i R²:每个舵机的独立拟合效果。

'''

'''
alpha=1.0       # 权重惩罚系数
平均 R²: 0.5971
平均 MSE: 0.011971
Servo 01 R²: 0.9960
Servo 02 R²: 0.8362
Servo 03 R²: 0.9228
Servo 04 R²: 0.4435
Servo 05 R²: 0.0152
Servo 06 R²: 0.9960
Servo 07 R²: 0.8362
Servo 08 R²: 0.9228
Servo 09 R²: 0.4435
Servo 10 R²: 0.0152
Servo 11 R²: 1.0000
Servo 12 R²: 1.0000
Servo 13 R²: 1.0000
Servo 14 R²: 0.6069
Servo 15 R²: 0.6069
Servo 16 R²: 0.2657
Servo 17 R²: 0.2657
Servo 18 R²: 0.8595
Servo 19 R²: 0.8595
Servo 20 R²: 0.2943
Servo 21 R²: 0.2943
Servo 22 R²: 0.5410
Servo 23 R²: 0.5410
Servo 24 R²: 0.1831
Servo 25 R²: 0.1831
'''

'''
alpha=0.0001
平均 R²: 0.7495
平均 MSE: 0.007373
Servo 01 R²: 0.9972
Servo 02 R²: 0.8561
Servo 03 R²: 0.9615
Servo 04 R²: 0.6492
Servo 05 R²: 0.0897
Servo 06 R²: 0.9972
Servo 07 R²: 0.8561
Servo 08 R²: 0.9615
Servo 09 R²: 0.6492
Servo 10 R²: 0.0897
Servo 11 R²: 1.0000
Servo 12 R²: 1.0000
Servo 13 R²: 1.0000
Servo 14 R²: 0.9038
Servo 15 R²: 0.9038
Servo 16 R²: 0.3153
Servo 17 R²: 0.3153
Servo 18 R²: 0.9263
Servo 19 R²: 0.9263
Servo 20 R²: 0.6621
Servo 21 R²: 0.6621
Servo 22 R²: 0.7706
Servo 23 R²: 0.7706
Servo 24 R²: 0.7364
Servo 25 R²: 0.7364
'''


'''
alpha=0
平均 R²: 0.7593
平均 MSE: 0.007077
Servo 01 R²: 0.9974
Servo 02 R²: 0.8495
Servo 03 R²: 0.9665
Servo 04 R²: 0.6722
Servo 05 R²: 0.1405
Servo 06 R²: 0.9974
Servo 07 R²: 0.8495
Servo 08 R²: 0.9665
Servo 09 R²: 0.6722
Servo 10 R²: 0.1405
Servo 11 R²: 1.0000
Servo 12 R²: 1.0000
Servo 13 R²: 1.0000
Servo 14 R²: 0.9149
Servo 15 R²: 0.9149
Servo 16 R²: 0.3371
Servo 17 R²: 0.3371
Servo 18 R²: 0.9202
Servo 19 R²: 0.9202
Servo 20 R²: 0.6685
Servo 21 R²: 0.6685
Servo 22 R²: 0.7844
Servo 23 R²: 0.7844
Servo 24 R²: 0.7400
Servo 25 R²: 0.7400
'''