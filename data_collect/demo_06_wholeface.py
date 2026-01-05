import socket
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from servo.det_face_livelink import PyLiveLinkFace
from servo.Obtain_61bs import get_61_blendshape
from servo.ServoCtrlKit_V3G02 import ServoCtrl

import time
import argparse
import json
import numpy as np


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=str, default="/dev/ttyACM0", help="Serial port of servo controller")
    parser.add_argument("--total_time_step", type=int, default=1000, help="采集总条数（随机采样的舵机姿态个数）")
    parser.add_argument("--sleep_time", type=float, default=1.5, help="每一步暂停时间（秒）")
    parser.add_argument("--json_output", type=str, default="servo_data.jsonl", help="数据输出的 json 文件路径")
    parser.add_argument("--arkit_port", type=int, default=8000, help="ARKit UDP port")
    return parser.parse_args()


class ArkitMsgDecode():
    def __init__(self, ip_address='0.0.0.0', port=8000):
        self.s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.s.bind((ip_address, port))
        self.s.setblocking(False)  # ✅ 非阻塞，配合“读缓冲区只取最新帧”的逻辑

    def receive_bs(self, timeout=0.1):
        """
        从 UDP 接收缓冲区读取所有数据，只返回最新一帧。
        """
        latest_data = None
        start_time = time.time()

        while True:
            try:
                data, addr = self.s.recvfrom(4096)
                success, live_link_face = PyLiveLinkFace.decode(data)
                if success:
                    blendshape_data = get_61_blendshape(live_link_face)
                    if blendshape_data is not None:
                        latest_data = blendshape_data
            except BlockingIOError:
                break
            except Exception as e:
                print(f"❌ Error: 接收或解析异常: {e}")
                break

            if time.time() - start_time > timeout:
                break

        return latest_data


import numpy as np
from typing import List, Tuple, Dict, Optional, Sequence

def make_servo_symmetric(
    servo_data: np.ndarray,
    servo_names: Sequence[str],
    *,
    include: Optional[Sequence[str]] = None,
    exclude: Optional[Sequence[str]] = None,
    strict: bool = False,
) -> Tuple[np.ndarray, List[Tuple[str, str]]]:
    """
    把所有 *Left 的列值覆盖到对应 *Right 列，实现左右对称（Left -> Right）。
    不做平均。

    Args:
        servo_data: shape (N, C) 的数组，例如 (1000, 25)
        servo_names: 长度为 C 的名字列表，与 servo_data 列一一对应
        include: 可选，仅处理名字中包含任一关键字的通道（如 ["jaw", "mouth"]）
        exclude: 可选，排除名字中包含任一关键字的通道
        strict: True 时，若存在 Left 但找不到对应 Right 会 raise；否则跳过

    Returns:
        (servo_data_out, pairs)
        servo_data_out: 处理后的数组（会复制一份，不原地改）
        pairs: 实际执行的 (left_name, right_name) 列表
    """
    servo_data = np.asarray(servo_data)
    if servo_data.ndim != 2:
        raise ValueError(f"servo_data 必须是二维数组，当前 shape={servo_data.shape}")
    if servo_data.shape[1] != len(servo_names):
        raise ValueError(f"列数不匹配：servo_data.shape[1]={servo_data.shape[1]} vs len(servo_names)={len(servo_names)}")

    def _pass_filter(name: str) -> bool:
        if include is not None and not any(k in name for k in include):
            return False
        if exclude is not None and any(k in name for k in exclude):
            return False
        return True

    name2idx: Dict[str, int] = {n: i for i, n in enumerate(servo_names)}
    pairs: List[Tuple[str, str]] = []

    # 找所有 Left->Right 对
    for n in servo_names:
        if not n.endswith("Left"):
            continue
        if not _pass_filter(n):
            continue

        rn = n[:-4] + "Right"  # replace "Left" -> "Right"（更稳一点）
        if rn not in name2idx:
            if strict:
                raise KeyError(f"找不到 {n} 对应的 {rn}")
            continue

        pairs.append((n, rn))

    # 执行覆盖：Right = Left
    out = servo_data.copy()
    for ln, rn in pairs:
        li, ri = name2idx[ln], name2idx[rn]
        out[:, ri] = out[:, li]

    return out, pairs


def sample_servo_space(param_ranges, N=10000, initial_msg=None, seed=None):
    """
    与你“采集图片代码”一致：每个维度离散化后独立随机采样，再拼成 25 维。
    param_ranges[name] = (low, high, steps)
    """
    if seed is not None:
        np.random.seed(seed)

    param_names = list(param_ranges.keys())
    # servo_data = np.zeros((N, len(param_names)), dtype=np.float32)
    servo_data = np.tile(initial_msg[1], (N, 1))


    for i, name in enumerate(param_names):
        low, high, steps = param_ranges[name]
        choices = np.linspace(low, high, steps, dtype=np.float32)
        idx = initial_msg[0].index(name)
        servo_data[:, idx] = np.random.choice(choices, size=N, replace=True)

    # 让左右对称的代码
    servo_data, used_pairs = make_servo_symmetric(servo_data, initial_msg[0])

    return servo_data, param_names


if __name__ == "__main__":
    args = parse_args()

    # ========== 初始化 ARKit 接收 ==========
    Bsdecoder = ArkitMsgDecode(port=args.arkit_port)
    blendshape_data = Bsdecoder.receive_bs()
    print("数据预接收完成\n", blendshape_data)

    # ========== 初始化舵机控制器 ==========
    ctrl = ServoCtrl(args.port)
    initial_msg = [ctrl._index_to_attr, ctrl.initValue] 
    # ========== ① 使用“采集图片代码”同款舵机参数生成策略 ==========
    param_ranges = {
        "left_blink":          (0.1, 1.0, 10),
        "left_eye_erect":      (0.1, 0.9, 9),
        "left_eye_level":      (0.0, 1.0, 11),
        "left_eyebrow_erect":  (0.0, 1.0, 11),
        "left_eyebrow_level":  (0.0, 1.0, 11),

        "right_blink":         (0.1, 1.0, 10),
        "right_eye_erect":     (0.1, 0.9,  9),
        "right_eye_level":     (0.0, 1.0, 11),
        "right_eyebrow_erect": (0.0, 1.0, 11),
        "right_eyebrow_level": (0.0, 1.0, 11),

        "head_dian":           (0.5, 0.5,  1),
        "head_yao":            (0.5, 0.5,  1),
        "head_bai":            (0.5, 0.5,  1),

        "mouthUpperUpLeft":     (0.1, 1.0, 10),
        "mouthUpperUpRight":    (0.1, 1.0, 10),
        "mouthLowerDownLeft":   (0.0, 1.0, 11),
        "mouthLowerDownRight":  (0.0, 1.0, 11),

        "mouthCornerUpLeft":     (0.0, 0.7, 8),
        "mouthCornerUpRight":    (0.0, 0.7, 8),
        "mouthCornerDownLeft":   (0.5, 0.5, 1),
        "mouthCornerDownRight":  (0.5, 0.5, 1),
        
        "jawFrontLeft":   (0.0, 1.0, 11),
        "jawFrontRight":  (0.0, 1.0, 11),
        "jawBackLeft":    (0.0, 0.7,  8),
        "jawBackRight":   (0.0, 0.7,  8),
    }

    # 生成 N = total_time_step 条 25维舵机姿态
    servo_dic, names = sample_servo_space(param_ranges, N=args.total_time_step, initial_msg=initial_msg)
    print("servo_dic.shape =", servo_dic.shape)  # (N, 25)

    # ========== 主循环：下发舵机 + 采 ARKit ==========
    start_time = time.time()

    # 建议：每次运行新文件，避免 append 到旧文件导致混乱
    # 如果你想保留 append 行为，把下面这段删除即可
    if os.path.exists(args.json_output):
        print(f"⚠️ 输出文件已存在，将继续追加：{args.json_output}")

    for i, servo_values in enumerate(servo_dic):
        # ① 下发舵机（与图片采集版本一致）
        ctrl.setmsg(servo_values.tolist())
        ctrl.send()

        time.sleep(args.sleep_time)

        # ② 采集 ARKit（只取最新一帧）
        bs = Bsdecoder.receive_bs()

        # ③ 写记录
        record = [i, round(time.time() - start_time, 5), ctrl.msgs, bs]
        print(record)

        with open(args.json_output, "a") as f:
            f.write(json.dumps(record) + "\n")
