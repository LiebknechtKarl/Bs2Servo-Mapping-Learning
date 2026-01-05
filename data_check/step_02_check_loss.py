import json
import numpy as np
import matplotlib
matplotlib.use("Agg")   # 必须：无界面后端

import matplotlib.pyplot as plt
import numpy as np
import os

if __name__ == "__main__":
    loaded_data = []
    with open("check.jsonl", "r") as f:
    # with open("servo_data_woman_mouth_2512250950.jsonl", "r") as f:
    # with open("servo_data_2511031500.jsonl", "r") as f:


        for line in f:
            line = line.strip()
            if line:  # 忽略空行
                loaded_data.append(json.loads(line))

    time_step = [row[0] for row in loaded_data]
    time_stamp = [row[1] for row in loaded_data]
    servo_positions = np.array([row[2] for row in loaded_data])


    # 提取每一行中的字典
    dict_list = [row[-1] for row in loaded_data]
    # 获取字典的 key 顺序（你也可以自己定义）
    keys = list(dict_list[0].keys())   # ['head_dian', 'left_blink']
    # 提取对应的 values 并组合成二维数组
    bs_array = np.array([[d[k] for k in keys] for d in dict_list])

    # print('servo_positions shape:', servo_positions.shape)  # (N, 25)
    # print('bs_array shape:', bs_array.shape)                # (N, 61)

    bs_loss_list = []
    servo_loss_list = []

    for i in range(int(len(loaded_data)/2)):
        bs_slice = bs_array[2*i, :]
        bs_slice_ = bs_array[2*i + 1, :]
        servo_slice = servo_positions[2*i, :]
        servo_slice_ = servo_positions[2*i + 1, :]

        bs_loss_list.append(abs(bs_slice - bs_slice_))
        servo_loss_list.append(abs(servo_slice - servo_slice_))


        # pass
        # print(loaded_data[i][2])
        # print(loaded_data[i][3])
    bs_loss_array = np.array(bs_loss_list)
    servo_loss_array = np.array(servo_loss_list)

    mean_values = bs_loss_array.mean(axis=0)
    # print(mean_values.shape)  # (61,)    

    print('舵机检验loss:\t', servo_loss_array.mean())
    print('表情检验loss:\t', bs_loss_array.mean())
    print('舵机检验指标\n', servo_loss_array.mean(axis=0))
    print('表情检验指标\n', bs_loss_array.mean(axis=0))
    print('表情检验最大指标\n', bs_loss_array.max(axis=0))
    print('表情检验全部bs最大\n', bs_loss_array.max())

    # 保存图片可视化
    save_path = os.path.dirname(__file__) + "/tmp/bs_loss_heatmap.png"
    plt.figure(figsize=(14, 4))
    plt.imshow(
        bs_loss_array,
        aspect="auto",
        cmap="hot",
        origin="lower",
        vmin=0.0,
        vmax=0.5          # 与你的 max≈0.46 匹配，便于对比
    )
    plt.colorbar(label="Loss value")
    plt.xlabel("Blendshape Index (0–60)")
    plt.ylabel("Sample Index (0–9)")
    plt.title("BS Loss Heatmap")

    plt.tight_layout()
    plt.savefig(save_path, dpi=200)
    plt.close()

    print(f"Heatmap saved to {save_path}")