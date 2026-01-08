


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

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=str, default="/dev/ttyACM0", help="Serial port of servo controller")
    parser.add_argument("--sleep_time", type=float, default=1.0, help="每一步暂停时间（秒）")
    parser.add_argument("--json_input", type=str, default="collect_time_servo_bs/regular_data202511131513.jsonl", help="提前准备的bs文件路径")

    # parser.add_argument("--json_output", type=str, default="collect_time_servo_bs/bs_servo_data_"+ datetime.datetime.now().strftime("%Y%m%d%H%M") + ".jsonl", help="数据输出的 json 文件路径")
    parser.add_argument("--json_output", type=str, default="collect_time_servo_bs/bs_servo_data.jsonl", help="数据输出的 json 文件路径")
   
    return parser.parse_args()


class ArkitMsgDecode():
    def __init__(self, ip_address = '0.0.0.0', port = 8000):
        self.s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.s.bind((ip_address, port))  # 50 --> droid ip

    def receive_bs(self, timeout=0.1):
        """
        从 UDP 接收缓冲区读取所有数据，只返回最新一帧。
        """
        latest_data = None
        start_time = time.time()

        while True:
            try:
                data, addr = self.s.recvfrom(1024)
                success, live_link_face = PyLiveLinkFace.decode(data)
                if success:
                    blendshape_data = get_61_blendshape(live_link_face)
                    if blendshape_data is not None:
                        latest_data = blendshape_data  # 只保留最新的
            except BlockingIOError:
                # 没有更多数据时退出
                break
            except Exception as e:
                print(f"❌ Error: 接收或解析异常: {e}")
                break

            # 超时保护，防止死循环
            if time.time() - start_time > timeout:
                break

        if latest_data is None:
            print("⚠️ 未获取到有效BlendShape数据")

        return latest_data


if __name__ == "__main__":

    # ========== 参数解析 ==========
    args = parse_args()

    # ========== 初始化控制器 ==========
    Bsdecoder = ArkitMsgDecode()
    blendshape_data = Bsdecoder.receive_bs()
    print('数据预接收完成\n', blendshape_data)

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
    i = 0
    for data_slice in loaded_data:                                                   # 遍历时间步
        bs_dict = data_slice["blendshapes"]
        head_list, mouth_list = manual_model(bs_dict)

        all_servos = head_list + mouth_list
        ctrl.setmsg(all_servos)
        ctrl.send()

        time.sleep(0.5)  # 确保舵机有时间响应
        # 构建记录
        record = [i, data_slice['timestamp'], ctrl.msgs, Bsdecoder.receive_bs()]
        print(record)

        # 追加到 json 文件
        with open(args.json_output, "a") as f:                                              # 追加模式
            f.write(json.dumps(record) + "\n")

        time.sleep(args.sleep_time)
        i = i+1
