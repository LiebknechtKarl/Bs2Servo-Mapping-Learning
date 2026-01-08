import cv2
from flask import Flask, render_template_string, Response, jsonify

app = Flask(__name__)

# -----------------------------
# ① 扫描可用摄像头
# -----------------------------
def list_cameras(max_tested=10):
    cams = []
    for cam_id in range(max_tested):
        cap = cv2.VideoCapture(cam_id)
        if cap.isOpened():
            cams.append(cam_id)
            cap.release()
    return cams


# -----------------------------
# ② 视频流生成器
# -----------------------------
def gen_frames(cam_id):
    cap = cv2.VideoCapture(cam_id)
    if not cap.isOpened():
        print(f"Camera {cam_id} failed to open.")
        return

    while True:
        success, frame = cap.read()
        if not success:
            break

        # JPEG 编码
        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()

        # 推流
        yield (
            b'--frame\r\n'
            b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n'
        )


# -----------------------------
# ③ 首页：显示摄像头列表
# -----------------------------
HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>Camera Viewer</title>
</head>
<body style="font-family: Arial;">

<h2>📷 可用摄像头列表</h2>

<div id="cams"></div>

<script>
async function loadCams() {
    let res = await fetch("/list_cams");
    let cams = await res.json();

    let html = "";
    cams.forEach(id => {
        html += `
            <div style="margin:10px;">
                <h3>Camera ID: ${id}</h3>
                <img src="/video_feed/${id}" width="480" />
            </div>
        `;
    });

    document.getElementById("cams").innerHTML = html;
}

loadCams();
</script>

</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(HTML_PAGE)


@app.route("/list_cams")
def get_cam_list():
    cams = list_cameras()
    print("Detected Cameras:", cams)
    return jsonify(cams)


@app.route("/video_feed/<int:cam_id>")
def video_feed(cam_id):
    return Response(gen_frames(cam_id),
                    mimetype='multipart/x-mixed-replace; boundary=frame')


# -----------------------------
# 启动
# -----------------------------
if __name__ == "__main__":
    # print("🌐 Web Camera Viewer Running at http://127.0.0.1:5000")
    video_port = 5001
    print(f"🌐 Web Camera Viewer Running at http://127.0.0.1:{video_port}")

    app.run(host="0.0.0.0", port=video_port, debug=True)
