import json
import numpy as np

loaded_data = []
# with open("servo_data.jsonl", "r") as f:
with open("servo_data_2510281030.jsonl", "r") as f:

    for line in f:
        line = line.strip()
        if line:  # 忽略空行
            loaded_data.append(json.loads(line))

print(f"总条目数: {len(loaded_data)}")
print("前5条数据:", loaded_data[:5])
print(loaded_data[0][3]['HeadYaw'])  # 示例：访问第一条记录的HeadYaw值


# first_column = np.array(loaded_data)

time_step = [row[0] for row in loaded_data]
time_stamp = [row[1] for row in loaded_data]
servo_positions = np.array([row[2] for row in loaded_data])


# 提取每一行中的字典
dict_list = [row[-1] for row in loaded_data]
# 获取字典的 key 顺序（你也可以自己定义）
keys = list(dict_list[0].keys())   # ['head_dian', 'left_blink']
# 提取对应的 values 并组合成二维数组
bs_array = np.array([[d[k] for k in keys] for d in dict_list])


print('servo_positions shape:', servo_positions.shape)  # (N, 25)
print('bs_array shape:', bs_array.shape)                # (N, 61)



# len(loaded_data[0][2])    25
# len(loaded_data[0][3])    61