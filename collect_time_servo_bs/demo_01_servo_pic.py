import argparse
from servo.ServoCtrlKit_v3 import ServoCtrl  
import time
import numpy as np
import cv2
import json
import os
def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=str, default="/dev/ttyACM0", help="Serial port of servo controller")
    parser.add_argument("--sleep_time", type=float, default=1.0, help="每一步暂停时间（秒）")
    parser.add_argument("--json_input", type=str, default="collect_time_servo_bs/regular_data202511131513.jsonl", help="提前准备的bs文件路径")
    # parser.add_argument("--json_output", type=str, default="collect_time_servo_bs/bs_servo_data_"+ datetime.datetime.now().strftime("%Y%m%d%H%M") + ".jsonl", help="数据输出的 json 文件路径")
    parser.add_argument("--json_output", type=str, default="collect_time_servo_bs/bs_servo_pic_data.jsonl", help="数据输出的 json 文件路径")
    return parser.parse_args()

def sample_servo_space(param_ranges, N=10000):
    param_names = list(param_ranges.keys())
    servo_data = np.zeros((N, len(param_names)))

    for i, name in enumerate(param_names):
        low, high, steps = param_ranges[name]

        # 这个参数的离散采样点
        choices = np.linspace(low, high, steps)

        # 随机从这些点中选 N 次
        servo_data[:, i] = np.random.choice(choices, size=N)

    return servo_data, param_names

if __name__ == "__main__":

    # ========== 参数解析 ==========
    args = parse_args()

    param_ranges = {
        "left_blink":          (0.2, 1.0,  9),   # (min, max, num_samples)
        "left_eye_erect":      (0.0, 1.0,  11),
        "left_eye_level":      (0.0, 1.0,  11),
        "left_eyebrow_erect":  (0.0, 1.0,  11),
        "left_eyebrow_level":  (0.0, 1.0,  11),

        "right_blink":         (0.2, 1.0,  9),
        "right_eye_erect":     (0.0, 1.0,  11),
        "right_eye_level":     (0.0, 1.0,  11),
        "right_eyebrow_erect": (0.0, 1.0,  11),
        "right_eyebrow_level": (0.0, 1.0,  11),

        "head_dian":           (0.5, 0.5,  1),
        "head_yao":            (0.5, 0.5,  1),
        "head_bai":            (0.5, 0.5,  1),

        "mouthUpperUpLeft":     (0.0, 1.0, 11),
        "mouthUpperUpRight":    (0.0, 1.0, 11),
        "mouthLowerDownLeft":   (0.0, 1.0, 11),
        "mouthLowerDownRight":  (0.0, 1.0, 11),

        "mouthCornerUpLeft":     (0.0, 1.0, 11),
        "mouthCornerUpRight":    (0.0, 1.0, 11),
        "mouthCornerDownLeft":   (0.0, 1.0, 11),
        "mouthCornerDownRight":  (0.0, 1.0, 11),

        "jawFrontLeft":   (0.0, 1.0, 11),
        "jawFrontRight":  (0.0, 1.0, 11),
        "jawBackLeft":    (0.0, 1.0, 11),
        "jawBackRight":   (0.0, 1.0, 11),
    }

    servo_dic, names = sample_servo_space(param_ranges, N=10000)
    print(servo_dic)   # (10000, 25)

    print(servo_dic.shape)   # (10000, 25)

    ctrl = ServoCtrl(args.port)

    # ========== 主循环 ==========
    start_time = time.time()
    # ========== 主循环 ==========
    # cap = cv2.VideoCapture(0)   # 打开摄像头 0
    cap = cv2.VideoCapture(2)   # 打开摄像头 0

    if not cap.isOpened():
        raise RuntimeError("❌ 摄像头无法打开")
    # -------- 摄像头预热 --------
    warmup_frames = 20  # 预热帧数（可调）

    print("🌡 正在预热摄像头...")
    for _ in range(warmup_frames):
        cap.read()  # 读取但丢弃

    print("📷 摄像头预热完成！")

    # -------- 正式使用 --------

    i = 0

    start_time = time.time()

    for servo_values in servo_dic:
        time_stamp = time.time() - start_time
        print(servo_values)


        # ctrl.setmsg(all_servos)
        ctrl.setmsg(servo_values)

        ctrl.send()
        time.sleep(0.8)  # 确保舵机有时间响应

        # --------------------------------------------------
        # 📸  这里开始：拍照 + 保存
        # --------------------------------------------------
        ret, frame = cap.read()
        if not ret:
            print("⚠️ 摄像头读取失败，跳过该帧。")
        else:
            image_name = f"frame_{i:05d}.jpg"
            img_path = "collect_time_servo_bs/capture_frames/" + image_name
            os.makedirs("collect_time_servo_bs/capture_frames", exist_ok=True)
            cv2.imwrite(img_path, frame)
            print(f"📸 已保存照片：{img_path}")

        # --------------------------------------------------
        # 📡 记录 ARKit 最新数据（可选）
        # --------------------------------------------------
        record = [i, 
                  time_stamp, 
                  ctrl.msgs, 
                  {},                          # bs 此处为空
                  image_name]

        print(record)

        # 写入 jsonl
        with open(args.json_output, "a") as f:
            f.write(json.dumps(record) + "\n")

        # time.sleep(args.sleep_time)
        i += 1

    # 循环结束后关闭摄像头
    cap.release()
    cv2.destroyAllWindows()






