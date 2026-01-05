import socket
import sys, os
import argparse
import time
import json
import cv2
from flask import Flask, Response
import sys,os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from servo.ServoCtrlKit_v3 import ServoCtrl
from servo.bs61_servo import manual_model
from threading import Thread

# Flask 实例
app = Flask(__name__)

# 参数解析
def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=str, default="/dev/ttyACM0", help="Serial port of servo controller")
    parser.add_argument("--sleep_time", type=float, default=1.0, help="每一步暂停时间（秒）")
    parser.add_argument("--json_input", type=str, default="collect_time_servo_bs/regular_data202511131513.jsonl", help="提前准备的bs文件路径")
    parser.add_argument("--json_output", type=str, default="collect_time_servo_bs/bs_servo_pic_data.jsonl", help="数据输出的 json 文件路径")
    parser.add_argument("--web_port", type=int, default=5000, help="Flask 服务器端口")  # 添加 web 端口
    return parser.parse_args()

# 摄像头读取线程
def capture_frame(cap, frame_queue):
    while True:
        ret, frame = cap.read()
        if ret:
            # 确保 frame_queue 保持长度不超过一定值
            if len(frame_queue) > 10:
                frame_queue.pop(0)
            frame_queue.append(frame)

# 获取摄像头 MJPEG 流
def generate_frame(cap, frame_queue):
    while True:
        if len(frame_queue) > 0:
            frame = frame_queue[-1]  # 总是使用最新的一帧
            ret, jpeg = cv2.imencode('.jpg', frame)
            if ret:
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + jpeg.tobytes() + b'\r\n\r\n')
        else:
            time.sleep(0.1)

# 启动 Flask 服务并显示摄像头流
@app.route('/video_feed')
def video_feed():
    return Response(generate_frame(cap, frame_queue), mimetype='multipart/x-mixed-replace; boundary=frame')

# 启动 Flask 服务器
def start_flask():
    app.run(host='0.0.0.0', port=args.web_port, threaded=True)

if __name__ == "__main__":
    # 参数解析
    args = parse_args()

    # 初始化舵机控制器
    ctrl = ServoCtrl(args.port)
    Total_Servo = ServoCtrl._index_to_attr

    # 读取数据
    input_file = args.json_input
    loaded_data = []
    with open(input_file, "r") as f:
        for line in f:
            line = line.strip()
            if line:  # 忽略空行
                loaded_data.append(json.loads(line))
    print(f"总共读取 {len(loaded_data)} 条数据.")

    # 摄像头初始化
    cap = cv2.VideoCapture(0)  # 使用摄像头 0
    if not cap.isOpened():
        raise RuntimeError("❌ 摄像头无法打开")

    # 预热摄像头
    warmup_frames = 20
    print("🌡 正在预热摄像头...")
    for _ in range(warmup_frames):
        cap.read()  # 读取但丢弃
    print("📷 摄像头预热完成！")

    # 摄像头帧队列
    frame_queue = []

    # 启动摄像头读取线程
    capture_thread = Thread(target=capture_frame, args=(cap, frame_queue))
    capture_thread.daemon = True
    capture_thread.start()

    # 启动 Flask 服务
    flask_thread = Thread(target=start_flask)
    flask_thread.daemon = True
    flask_thread.start()

    # 主循环
    i = 0
    for data_slice in loaded_data:
        bs_dict = data_slice["blendshapes"]
        head_list, mouth_list = manual_model(bs_dict)

        all_servos = head_list + mouth_list
        ctrl.setmsg(all_servos)
        ctrl.send()

        time.sleep(0.8)  # 确保舵机有时间响应

        # --------------------------------------------------
        # 摄像头拍照并保存
        # --------------------------------------------------
        if len(frame_queue) > 0:
            frame = frame_queue.pop(0)
            image_name = f"frame_{i:05d}.jpg"
            img_path = "collect_time_servo_bs/capture_frames/" + image_name
            os.makedirs("collect_time_servo_bs/capture_frames", exist_ok=True)
            cv2.imwrite(img_path, frame)
            print(f"📸 已保存照片：{img_path}")

        # --------------------------------------------------
        # 记录数据（包括照片路径）
        # --------------------------------------------------
        record = [i, data_slice['timestamp'], ctrl.msgs, {}, image_name]

        print(record)

        # 写入 jsonl
        with open(args.json_output, "a") as f:
            f.write(json.dumps(record) + "\n")

        i += 1

    # 释放摄像头资源
    cap.release()
    cv2.destroyAllWindows()
