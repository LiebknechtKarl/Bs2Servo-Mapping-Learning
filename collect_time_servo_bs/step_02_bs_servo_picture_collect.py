


import socket
import sys,os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from servo.det_face_livelink import PyLiveLinkFace
from servo.Obtain_61bs import get_61_blendshape
from servo.bs61_servo import manual_model
import datetime

from serial import *
import time
import random
import math
import sys, os
import argparse
import time
import json
from servo.ServoCtrlKit_v3 import ServoCtrl  
import cv2

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=str, default="/dev/ttyACM0", help="Serial port of servo controller")
    parser.add_argument("--sleep_time", type=float, default=1.0, help="每一步暂停时间（秒）")
    parser.add_argument("--json_input", type=str, default="collect_time_servo_bs/regular_data202511131513.jsonl", help="提前准备的bs文件路径")

    # parser.add_argument("--json_output", type=str, default="collect_time_servo_bs/bs_servo_data_"+ datetime.datetime.now().strftime("%Y%m%d%H%M") + ".jsonl", help="数据输出的 json 文件路径")
    parser.add_argument("--json_output", type=str, default="collect_time_servo_bs/bs_servo_pic_data.jsonl", help="数据输出的 json 文件路径")
   
    return parser.parse_args()


if __name__ == "__main__":

    # ========== 参数解析 ==========
    args = parse_args()

    # ========== 初始化控制器 ==========
    # Bsdecoder = ArkitMsgDecode()
    # blendshape_data = Bsdecoder.receive_bs()
    # print('数据预接收完成\n', blendshape_data)

    ctrl = ServoCtrl(args.port)
    Total_Servo = ServoCtrl._index_to_attr

    # ========== 读取数据 ==========
    input_file = args.json_input     # 原始文件路径

    loaded_data = []
    with open(input_file, "r") as f:
        for line in f:
            line = line.strip()
            if line:  # 忽略空行
                loaded_data.append(json.loads(line))
    print(f"总共读取 {len(loaded_data)} 条数据.") 

    # ========== 主循环 ==========
    start_time = time.time()
    # ========== 主循环 ==========
    cap = cv2.VideoCapture(0)   # 打开摄像头 0
    # cap = cv2.VideoCapture(2)   # 打开摄像头 0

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
    for data_slice in loaded_data:
        bs_dict = data_slice["blendshapes"]
        head_list, mouth_list = manual_model(bs_dict)

        all_servos = head_list + mouth_list
        ctrl.setmsg(all_servos)
        ctrl.send()

        # --- 给舵机一点反应时间 ---
        # time.sleep(0.3)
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
        # latest_bs = Bsdecoder.receive_bs()

        # 构建记录（含照片路径）
        # record = {
        #     "index": i,
        #     "timestamp": data_slice['timestamp'],
        #     "servo": ctrl.msgs,
        #     "blendshape": {},               # bs 此处为空
        #     "image": img_path
        # }
        record = [i, 
                  data_slice['timestamp'], 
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

