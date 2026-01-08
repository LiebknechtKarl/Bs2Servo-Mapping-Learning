import json
import numpy as np
import datetime

if __name__ == "__main__":

    input_file = "collect_time_servo_bs/arkitbs_202511131442.jsonl"     # 原始文件路径
    output_file = "collect_time_servo_bs/regular_data"+ datetime.datetime.now().strftime("%Y%m%d%H%M") +".jsonl"  # 筛选后保存路径

    loaded_data = []
    with open(input_file, "r") as f:
        for line in f:
            line = line.strip()
            if line:  # 忽略空行
                loaded_data.append(json.loads(line))
    print(f"总共读取 {len(loaded_data)} 条数据.")

    filtered = []
    prev_time = None
    # min_interval = 1 / 60  # 秒（约 0.0167s）
    min_interval = 1 / 80  # 秒（约 0.0167s）


    for item in loaded_data:
        timestamp = item["timestamp"]
        if prev_time is None or (timestamp - prev_time) >= min_interval:
            filtered.append(item)
            prev_time = timestamp

    print(f"原始数据: {len(loaded_data)} 条")
    print(f"筛选后: {len(filtered)} 条")

    # 保存为新的 jsonl 文件
    with open(output_file, "w") as f:
        for item in filtered:
            f.write(json.dumps(item) + "\n")

    print(f"筛选后的数据已保存到 {output_file}")

