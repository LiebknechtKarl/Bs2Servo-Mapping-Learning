从 arkitbs  读取原始保存的bs系数

collect_time_servo_bs/step_01_time_check.py
从一个 .jsonl 文件中读取一系列带 timestamp 的 ARKit blendshape 数据，将其按固定的时间间隔（例如 80 FPS ≈ 1/80 秒）进行筛选（降采样），剔除比1/80采样率高的数据，最后保存为新的 .jsonl 文件。


collect_time_servo_bs/step_02_bs_servo_collect.py
加载 jsonl 数据
        ↓
遍历每一帧 blendshapes
        ↓
manual_model() 转舵机角度
        ↓
舵机控制器执行动作
        ↓
读取实时 ARKit 最新数据
        ↓
写入输出 jsonl 数据集
