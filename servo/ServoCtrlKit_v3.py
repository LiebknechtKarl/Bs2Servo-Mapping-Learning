from serial import *
import time
import random
import math

# TODO: 从xml文件直接读取配置
class Servo:
    def __init__(self, id, jdStart, jdMax, jdMin, fScale, fOffSet, pos, dir):
        self.id = id
        self.jdStart = jdStart
        self.jdMax = jdMax
        self.jdMin = jdMin
        self.fScale = fScale
        self.fOffSet = fOffSet
        self.pos = pos
        self.dir = dir

left_blink          = Servo(107, 1500, 2000, 1100, 1, 0, 0, 0) # 左眨眼
left_eye_erect      = Servo(104, 1500, 1800, 1200, 1, 0, 0, 0) # 左眼竖
left_eye_level      = Servo(103, 1500, 1750, 1250, 1, 0, 0, 0) # 左眼平
left_eyebrow_erect  = Servo(105, 1500, 1500,  900, 1, 0, 0, 1) # 左挑眉
left_eyebrow_level  = Servo(106, 1500, 2300, 1500, 1, 0, 0, 0) # 左皱眉

right_blink         = Servo(207, 1500, 1900, 1000, 1, 0, 0, 1) # 右眨眼
right_eye_erect     = Servo(204, 1500, 1800, 1200, 1, 0, 0, 1) # 右眼竖
right_eye_level     = Servo(203, 1500, 1750, 1250, 1, 0, 0, 0) # 右眼平
right_eyebrow_erect = Servo(205, 1500, 2100, 1500, 1, 0, 0, 0) # 右挑眉
right_eyebrow_level = Servo(206, 1500, 1500,  800, 1, 0, 0, 1) # 右皱眉

# head_dian           = Servo(101, 1500, 1900, 1050, 1, 0, 0, 1) # 点头
head_dian           = Servo(101, 1500, 1900, 1050, 1, 0, 0, 0) # 点头
head_yao            = Servo(202, 1500, 2500,  500, 1, 0, 0, 0) # 摇头
head_bai            = Servo(102, 1500, 2500,  500, 1, 0, 0, 0) # 摆头

mouthUpperUpLeft     = Servo(112, 1500, 2300, 1250, 1, 0, 0, 1) #左上唇
mouthUpperUpRight    = Servo(212, 1500, 1750,  700, 1, 0, 0, 0) #右上唇
# mouthUpperUpLeft     = Servo(112, 1000, 2300, 1250, 1, 0, 0, 0) #左上唇
# mouthUpperUpRight    = Servo(212, 1000, 1750,  700, 1, 0, 0, 1) #右上唇
mouthLowerDownLeft   = Servo(213, 1500, 1900, 1400, 1, 0, 0, 0) #左下唇
mouthLowerDownRight  = Servo(113, 1500, 1600, 1100, 1, 0, 0, 1) #右下唇
 
mouthCornerUpLeft    = Servo(110, 1500, 1800,  500, 1, 0, 0, 1) #左微笑上
mouthCornerUpRight   = Servo(210, 1500, 2500, 1200, 1, 0, 0, 0) #右微笑上
mouthCornerDownLeft  = Servo(111, 1500, 2000, 1000, 1, 0, 0, 1) #左微笑下
mouthCornerDownRight = Servo(211, 1500, 2000, 1000, 1, 0, 0, 0) #右微笑下

jawFrontLeft         = Servo(108, 1500, 2000, 1500, 1, 0, 0, 0) #左下颚提
jawFrontRight        = Servo(208, 1500, 1500, 1000, 1, 0, 0, 1) #右下颚提
jawBackLeft          = Servo(109, 1500, 2000, 1000, 1, 0, 0, 0) #左下颚拉
jawBackRight         = Servo(209, 1500, 2000, 1000, 1, 0, 0, 1) #右下颚拉

servos = [left_blink, left_eye_erect, left_eye_level, left_eyebrow_erect, left_eyebrow_level,
          right_blink, right_eye_erect, right_eye_level, right_eyebrow_erect, right_eyebrow_level,
          head_dian, head_yao, head_bai,
          mouthUpperUpLeft, mouthUpperUpRight, mouthLowerDownLeft, mouthLowerDownRight,
          mouthCornerUpLeft, mouthCornerUpRight, mouthCornerDownLeft, mouthCornerDownRight,
          jawFrontLeft, jawFrontRight, jawBackLeft, jawBackRight
]


class ServoCtrl(Serial):
    #*args, **kwargs 这种写法代表这个方法接受任意个数的参数
    def __init__(self, arg, *args, **kwargs):
        super().__init__(arg, *args, **kwargs)
        if self.is_open:
            print('Open Success')
        else:
            print('Open Error')

        self.left_blink          = 0.5
        self.left_eye_erect      = 0.5
        self.left_eye_level      = 0.5
        self.left_eyebrow_erect  = 0.5
        self.left_eyebrow_level  = 0.5

        self.right_blink         = 0.5
        self.right_eye_erect     = 0.5
        self.right_eye_level     = 0.5
        self.right_eyebrow_erect = 0.5
        self.right_eyebrow_level = 0.5

        self.head_dian           = 0.5
        self.head_yao            = 0.5
        self.head_bai            = 0.5

        self.mouthUpperUpLeft     = 0.76
        self.mouthUpperUpRight    = 0.76
        self.mouthLowerDownLeft   = 0.2
        self.mouthLowerDownRight  = 0.2

        self.mouthCornerUpLeft    = 0.23
        self.mouthCornerUpRight   = 0.23
        self.mouthCornerDownLeft  = 0.5
        self.mouthCornerDownRight = 0.5

        self.jawFrontLeft         = 0.01
        self.jawFrontRight        = 0.01
        self.jawBackLeft          = 0.5
        self.jawBackRight         = 0.5

        self.initValue = self.msgs

    @property
    def msgs(self):
        return [
            self.left_blink, self.left_eye_erect, self.left_eye_level, self.left_eyebrow_erect, self.left_eyebrow_level,
            self.right_blink, self.right_eye_erect, self.right_eye_level, self.right_eyebrow_erect, self.right_eyebrow_level,
            self.head_dian, self.head_yao, self.head_bai,
            self.mouthUpperUpLeft, self.mouthUpperUpRight, self.mouthLowerDownLeft, self.mouthLowerDownRight,
            self.mouthCornerUpLeft, self.mouthCornerUpRight, self.mouthCornerDownLeft, self.mouthCornerDownRight,
            self.jawFrontLeft, self.jawFrontRight, self.jawBackLeft, self.jawBackRight
        ]

    # 定义索引到属性的映射
    _index_to_attr = [
        'left_blink', 'left_eye_erect', 'left_eye_level', 'left_eyebrow_erect',"left_eyebrow_level",
        'right_blink', 'right_eye_erect', 'right_eye_level', 'right_eyebrow_erect',"right_eyebrow_level",
        'head_dian', 'head_yao', 'head_bai',
        'mouthUpperUpLeft', 'mouthUpperUpRight', 'mouthLowerDownLeft', 'mouthLowerDownRight',
        'mouthCornerUpLeft', 'mouthCornerUpRight', 'mouthCornerDownLeft', 'mouthCornerDownRight',
        'jawFrontLeft', 'jawFrontRight', 'jawBackLeft', 'jawBackRight'
    ]

    # 通过索引修改属性值
    def __setitem__(self, index, value):
        if index < 0 or index >= len(self._index_to_attr):
            raise IndexError("Index out of range")
        setattr(self, self._index_to_attr[index], value)


    def setmsg(self, data):
        self.left_blink          = data[0]
        self.left_eye_erect      = data[1]
        self.left_eye_level      = data[2]
        self.left_eyebrow_erect  = data[3]
        self.left_eyebrow_level  = data[4]

        self.right_blink         = data[5]
        self.right_eye_erect     = data[6]
        self.right_eye_level     = data[7]
        self.right_eyebrow_erect = data[8]
        self.right_eyebrow_level = data[9]

        self.head_dian           = data[10]
        self.head_yao            = data[11]
        self.head_bai            = data[12]

        self.mouthUpperUpLeft     = data[13]
        self.mouthUpperUpRight    = data[14]
        self.mouthLowerDownLeft   = data[15]
        self.mouthLowerDownRight  = data[16]

        self.mouthCornerUpLeft    = data[17]
        self.mouthCornerUpRight   = data[18]
        self.mouthCornerDownLeft  = data[19]
        self.mouthCornerDownRight = data[20]

        self.jawFrontLeft         = data[21]
        self.jawFrontRight        = data[22]
        self.jawBackLeft          = data[23]
        self.jawBackRight         = data[24]

    def send(self):
        # print(self.msgs)
        head = 0xaa
        num=0x00
        end=0x2f

        frameData = [head, num]

        servo_num = 0
        #msg[[95,1],[50,1],[],[],[]....]
        for node, servo in zip(self.msgs, servos):
            # print("node和servo的值为：",node,servo.pos)
            msg = (1 - servo.dir) * node + servo.dir * (1 - node)
            node = servo.jdMin+msg*(servo.jdMax-servo.jdMin)
            if node and node != servo.pos: # 目标位置改变
                if node != 0: # msg 没有值
                    # 限幅
                    if node > servo.jdMax:
                        node = servo.jdMax
                    if node < servo.jdMin:
                        node = servo.jdMin
                    servo.pos = node
                    node = int((node + servo.fOffSet) * servo.fScale)
                    pos_l = node & 0xFF
                    pos_h = (node >> 8) & 0xFF
                    id = servo.id & 0xFF
                    # print(servo.id)
                    # print(pos_h,pos_l)
                    frameData.extend([id, pos_h, pos_l])
                    servo_num += 1
        if servo_num == 0:
            return
        # print("servo_num的值为：",servo_num)
        num=servo_num
        frameData[1] = num
        frameData.extend([end])


        # for i in range(len(frameData)):
        #     # print("{0:0.2x} ".format(frameData[i]), end='')
        #     # print(frameData[i])
        if self.is_open:
            self.write(frameData)
            # print('send to servo ok')


# ---------------- 主程序 ----------------
if __name__ == "__main__":



    ########################################## 下面增加的是一个简单的GUI，便于调试舵机，只有在此处有调用 删去不影响代码 ##########################################

    from serial import *
    import time
    import threading
    from flask import Flask, render_template, request, jsonify, render_template_string

    # ---------------- HTML 模板（内嵌） ----------------
    HTML_PAGE = """

    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8">
    <title>Servo Web Control</title>
    <style>
    body { font-family: Arial; margin: 20px; }
    .container { display: flex; }
    .col { width: 50%; padding: 10px; }
    .block { margin-bottom: 20px; }
    label { font-weight: bold; display: block; }
    input[type=range] { width: 90%; }
    .reset-btn {
        padding: 10px 20px;
        background-color: #0078ff;
        color: white;
        border: none;
        font-size: 16px;
    }
    </style>
    </head>
    <body>

    <h2>🚀 Web 舵机控制界面</h2>

    <div class="container">

        <!-- 左列 -->
        <div class="col">
            {% for key, val, info in servo_list[:13] %}
            <div class="block">
                <label>{{key}} | {{info}}</label>
                <input type="range" min="0" max="1" step="0.01"
                    value="{{val}}" id="{{key}}"
                    oninput="sendUpdate()">
                <span id="{{key}}_value">{{val}}</span>
            </div>
            {% endfor %}
        </div>

        <!-- 右列 -->
        <div class="col">
            {% for key, val, info in servo_list[13:] %}
            <div class="block">
                <label>{{key}} | {{info}}</label>
                <input type="range" min="0" max="1" step="0.01"
                    value="{{val}}" id="{{key}}"
                    oninput="sendUpdate()">
                <span id="{{key}}_value">{{val}}</span>
            </div>
            {% endfor %}
        </div>

    </div>

    <button class="reset-btn" onclick="resetAll()">Reset All</button>

    <script>
    function sendUpdate() {
        let data = {};

        document.querySelectorAll("input[type=range]").forEach(sl => {
            data[sl.id] = parseFloat(sl.value);
            document.getElementById(sl.id + "_value").innerText = sl.value;
        });

        fetch("/update", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(data)
        });
    }

    // Reset All
    function resetAll() {
        fetch("/reset", {method: "POST"})
        .then(res => res.json())
        .then(resp => {
            let d = resp.data;
            for (let k in d) {
                let sl = document.getElementById(k);
                sl.value = d[k];
                document.getElementById(k + "_value").innerText = d[k];
            }
        });
    }
    </script>

    </body>
    </html>

    """

    # ---------------- 添加 Flask 后端 ----------------
    app = Flask(__name__)
    # app = Flask(__name__, template_folder="utils/servo")


    # 创建舵机控制器（仍然和你的原始代码一致）
    ctrl = ServoCtrl('/dev/ttyACM0')

    # 初始化
    data = ctrl.initValue
    ctrl.setmsg(data)
    ctrl.send()
    print("初始化舵机位置完成")

    # 用来在网页显示舵机名称、默认值、说明
    servo_meta = [
        ('left_blink', 0.5, '左 瞪眼 0.0 ---> 正常 0.5 ---> 闭眼 1.0'),
        ('left_eye_erect', 0.5, '左 眼球 上/中/下'),
        ('left_eye_level', 0.5, '左 眼球 左/中/右'),
        ('left_eyebrow_erect', 0.5, '左 眉毛 皱/中/挑'),
        ('left_eyebrow_level', 0.5, '左 眉毛 平/中/挤'),
        ('right_blink', 0.5, '右 瞪眼/正常/闭眼'),
        ('right_eye_erect', 0.5, '右 眼球 上/中/下'),
        ('right_eye_level', 0.5, '右 眼球 左/中/右'),
        ('right_eyebrow_erect', 0.5, '右 眉毛 皱/中/挑'),
        ('right_eyebrow_level', 0.5, '右 眉毛 平/中/挤'),
        ('head_dian', 0.5, '低头/中/抬头'),
        ('head_yao', 0.5, '摇头右/中/左'),
        ('head_bai', 0.5, '摆头右/中/左'),
        ('mouthUpperUpLeft', 0.76, '左上唇 上提/正常/下拉'),
        ('mouthUpperUpRight', 0.76, '右上唇 上提/正常/下拉'),
        ('mouthLowerDownLeft', 0.2, '左下唇 上提/正常/下拉'),
        ('mouthLowerDownRight', 0.2, '右下唇 上提/正常/下拉'),
        ('mouthCornerUpLeft', 0.23, '左嘴角  左/正常/右上提'),
        ('mouthCornerUpRight', 0.23, '右嘴角  左/正常/右上提'),
        ('mouthCornerDownLeft', 0.5, '左嘴角 左下拉/正常'),
        ('mouthCornerDownRight', 0.5, '右嘴角 右下拉/正常'),
        ('jawFrontLeft', 0.01, '左下颌 闭合/正常/下张'),
        ('jawFrontRight', 0.01, '右下颌 闭合/正常/下张'),
        ('jawBackLeft', 0.5, '左下颚 前拉/中/后拉'),
        ('jawBackRight', 0.5, '右下颚 前拉/中/后拉'),
    ]

    # 启动后台线程，不断发送舵机命令
    def send_loop():
        while True:
            ctrl.send()
            time.sleep(0.05)

    threading.Thread(target=send_loop, daemon=True).start()
    # ---------------- Web 路由 ----------------

    # 主界面
    @app.route("/")
    def index():
        # return render_template("utils/servo/index.html", servo_list=servo_meta)
        # return render_template("index.html", servo_list=servo_meta)
        # return render_template(HTML_PAGE, servo_list=servo_meta)
        return render_template_string(HTML_PAGE, servo_list=servo_meta)




    # 接收前端的实时更新数据
    @app.route("/update", methods=["POST"])
    def update():
        data = request.json  # JSON dict
        for key, value in data.items():
            setattr(ctrl, key, float(value))  # 更新 ServoCtrl 的属性
        return jsonify({"status": "ok"})

    # Reset All
    @app.route("/reset", methods=["POST"])
    def reset():
        for key, val, _ in servo_meta:
            setattr(ctrl, key, val)
        return jsonify({"status": "reset_ok", "data": {k: v for k, v, _ in servo_meta}})


    app.run(host="0.0.0.0", port=8900, debug=False)