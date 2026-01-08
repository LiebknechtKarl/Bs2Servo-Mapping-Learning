
import socket
from servo.det_face_livelink import PyLiveLinkFace
from servo.Obtain_61bs import get_61_blendshape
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
    parser.add_argument("--total_time_step", type=int, default=1000, help="数据采集的总个数")
    parser.add_argument("--sleep_time", type=float, default=1.0, help="每一步暂停时间（秒）")
    parser.add_argument("--servo_limit", type=float, default=0.2, help="舵机动作的范围减少幅度")
    parser.add_argument("--json_output", type=str, default="servo_data.jsonl", help="数据输出的 json 文件路径")
    # parser.add_argument("--servo_block_name", nargs="+", default=['blink', 'eye_erect'],help="关键字列表，用于匹配舵机组")
    parser.add_argument("--servo_block_name", nargs="+", default=['blink', 'eye_erect', 'eye_level', 'eyebrow_erect', 'eyebrow_level',
                                                                  'mouthUpperUp', 'mouthLowerDown', 'mouthCornerUp', 'mouthCornerDown','jawFront', 'jawBack'],
                                                                  help="关键字列表，用于匹配舵机组")

    '''
        # 可选复合关键字列表：  
        # 'blink', 'eye_erect', 'eye_level', 'eyebrow_erect', 'eyebrow_level',
        # 'dian', 'yao', 'bai',
        # 'mouthUpperUp', 'mouthLowerDown', 'mouthCornerUp', 'mouthCornerDown','jawFront', 'jawBack'

        'left_blink', 'left_eye_erect', 'left_eye_level', 'left_eyebrow_erect',"left_eyebrow_level",
        'right_blink', 'right_eye_erect', 'right_eye_level', 'right_eyebrow_erect',"right_eyebrow_level",
        'head_dian', 'head_yao', 'head_bai',
        'mouthUpperUpLeft', 'mouthUpperUpRight', 'mouthLowerDownLeft', 'mouthLowerDownRight',
        'mouthCornerUpLeft', 'mouthCornerUpRight', 'mouthCornerDownLeft', 'mouthCornerDownRight',
        'jawFrontLeft', 'jawFrontRight', 'jawBackLeft', 'jawBackRight'    
    '''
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

    servo_pairs = []
    # 根据关键字收集舵机组
    for key in args.servo_block_name:                                                       # 遍历关键字列表
        matched = [name for name in Total_Servo if key in name]
        if matched:
            servo_pairs.append(tuple(matched))
    print("控制的舵机:")
    for p in servo_pairs:
        print(p)

    # ========== 主循环 ==========
    start_time = time.time()
    for i in range(args.total_time_step):                                                   # 遍历时间步
        for pair in servo_pairs:                                                            # 遍历舵机组           
            value = random.uniform(0.0 + args.servo_limit, 1 - args.servo_limit)
            if any("blink" in name for name in pair):                                       # 如果是眨眼舵机组， 舵机角度只取极限值
                value = random.choice([0.0 + args.servo_limit, 1 - args.servo_limit])
            for attr_name in pair:                                                          # 遍历舵机组内的舵机
                setattr(ctrl, attr_name, value)

        ctrl.send()

        time.sleep(0.5)  # 确保舵机有时间响应
        # 构建记录
        record = [i, round(time.time() - start_time, 5), ctrl.msgs, Bsdecoder.receive_bs()]
        print(record)

        # 追加到 json 文件
        with open(args.json_output, "a") as f:                                              # 追加模式
            f.write(json.dumps(record) + "\n")

        time.sleep(args.sleep_time)
