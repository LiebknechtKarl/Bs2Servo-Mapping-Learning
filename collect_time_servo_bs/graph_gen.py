import torch


def graph_bs():
    nodes = [
        "EyeBlinkLeft", "EyeLookDownLeft", "EyeLookInLeft", "EyeLookOutLeft",
        "EyeLookUpLeft", "EyeSquintLeft", "EyeWideLeft",
        "EyeBlinkRight", "EyeLookDownRight", "EyeLookInRight", "EyeLookOutRight",
        "EyeLookUpRight", "EyeSquintRight", "EyeWideRight",
        "JawForward", "JawRight", "JawLeft", "JawOpen",
        "MouthClose", "MouthFunnel", "MouthPucker",
        "MouthRight", "MouthLeft",
        "MouthSmileLeft", "MouthSmileRight",
        "MouthFrownLeft", "MouthFrownRight",
        "MouthDimpleLeft", "MouthDimpleRight",
        "MouthStretchLeft", "MouthStretchRight",
        "MouthRollLower", "MouthRollUpper",
        "MouthShrugLower", "MouthShrugUpper",
        "MouthPressLeft", "MouthPressRight",
        "MouthLowerDownLeft", "MouthLowerDownRight",
        "MouthUpperUpLeft", "MouthUpperUpRight",
        "BrowDownLeft", "BrowDownRight",
        "BrowInnerUp", "BrowOuterUpLeft", "BrowOuterUpRight",
        "CheekPuff", "CheekSquintLeft", "CheekSquintRight",
        "NoseSneerLeft", "NoseSneerRight",
        "TongueOut",
        "HeadYaw", "HeadPitch", "HeadRoll",
        "LeftEyeYaw", "LeftEyePitch", "LeftEyeRoll",
        "RightEyeYaw", "RightEyePitch", "RightEyeRoll",
    ]

    edges = [
        # ---------------------- Eyes (Left) ----------------------
        ("EyeBlinkLeft", "EyeLookDownLeft"),
        ("EyeBlinkLeft", "EyeSquintLeft"),
        ("EyeLookDownLeft", "EyeLookInLeft"),
        ("EyeLookDownLeft", "EyeLookOutLeft"),
        ("EyeLookUpLeft", "EyeLookInLeft"),
        ("EyeLookUpLeft", "EyeLookOutLeft"),
        ("EyeSquintLeft", "EyeWideLeft"),

        # ---------------------- Eyes (Right) ----------------------
        ("EyeBlinkRight", "EyeLookDownRight"),
        ("EyeBlinkRight", "EyeSquintRight"),
        ("EyeLookDownRight", "EyeLookInRight"),
        ("EyeLookDownRight", "EyeLookOutRight"),
        ("EyeLookUpRight", "EyeLookInRight"),
        ("EyeLookUpRight", "EyeLookOutRight"),
        ("EyeSquintRight", "EyeWideRight"),

        # ---------------------- Eyes (Cross connections) ---------------------
        ("EyeBlinkLeft", "EyeBlinkRight"),
        ("EyeLookDownLeft", "EyeLookDownRight"),
        ("EyeLookInLeft", "EyeLookInRight"),
        ("EyeLookOutLeft", "EyeLookOutRight"),
        ("EyeLookUpLeft", "EyeLookUpRight"),
        ("EyeSquintLeft", "EyeSquintRight"),

        # ---------------------- Eye rotation + Region influence ---------------
        ("LeftEyePitch", "EyeLookUpLeft"),
        ("LeftEyePitch", "EyeLookDownLeft"),
        ("LeftEyeYaw", "EyeLookInLeft"),
        ("LeftEyeYaw", "EyeLookOutLeft"),

        ("RightEyePitch", "EyeLookUpRight"),
        ("RightEyePitch", "EyeLookDownRight"),
        ("RightEyeYaw", "EyeLookInRight"),
        ("RightEyeYaw", "EyeLookOutRight"),

        # ---------------------- Brows ----------------------
        ("BrowInnerUp", "BrowDownLeft"),
        ("BrowInnerUp", "BrowDownRight"),
        ("BrowDownLeft", "BrowOuterUpLeft"),
        ("BrowDownRight", "BrowOuterUpRight"),
        ("BrowOuterUpLeft", "BrowOuterUpRight"),

        # ---------------------- Cheeks ----------------------
        ("CheekPuff", "CheekSquintLeft"),
        ("CheekPuff", "CheekSquintRight"),
        ("CheekSquintLeft", "NoseSneerLeft"),
        ("CheekSquintRight", "NoseSneerRight"),

        # ---------------------- Nose ----------------------
        ("NoseSneerLeft", "NoseSneerRight"),

        # ---------------------- Jaw ----------------------
        ("JawOpen", "MouthClose"),
        ("JawOpen", "MouthLowerDownLeft"),
        ("JawOpen", "MouthLowerDownRight"),
        ("JawForward", "JawOpen"),
        ("JawLeft", "JawOpen"),
        ("JawRight", "JawOpen"),

        # ---------------------- Mouth Symmetric core ----------------------
        ("MouthLeft", "MouthRight"),
        ("MouthSmileLeft", "MouthSmileRight"),
        ("MouthFrownLeft", "MouthFrownRight"),
        ("MouthDimpleLeft", "MouthDimpleRight"),
        ("MouthStretchLeft", "MouthStretchRight"),
        ("MouthUpperUpLeft", "MouthUpperUpRight"),
        ("MouthLowerDownLeft", "MouthLowerDownRight"),

        # ---------------------- Mouth Local connectivity ----------------------
        ("MouthSmileLeft", "MouthDimpleLeft"),
        ("MouthDimpleLeft", "MouthStretchLeft"),
        ("MouthStretchLeft", "MouthLeft"),
        ("MouthLeft", "MouthFrownLeft"),
        ("MouthShrugUpper", "MouthUpperUpLeft"),
        ("MouthShrugUpper", "MouthUpperUpRight"),

        ("MouthSmileRight", "MouthDimpleRight"),
        ("MouthDimpleRight", "MouthStretchRight"),
        ("MouthStretchRight", "MouthRight"),
        ("MouthRight", "MouthFrownRight"),
        ("MouthShrugLower", "MouthLowerDownLeft"),
        ("MouthShrugLower", "MouthLowerDownRight"),

        # ---------------------- Tongue ----------------------
        ("TongueOut", "JawOpen"),

        # ---------------------- Head pose ----------------------
        ("HeadYaw", "JawOpen"),
        ("HeadPitch", "JawOpen"),
        ("HeadRoll", "JawOpen"),
    ]


    node2id = {name: i for i, name in enumerate(nodes)}
    # edge_index = [[node2id[a], node2id[b]] for (a, b) in edges]
    edge_index = torch.tensor(
        [[node2id[a], node2id[b]] for (a, b) in edges],
        dtype=torch.long
    ).t().contiguous()

    edge_index = torch.cat([edge_index, edge_index.flip(0)], dim=1)
    return edge_index

def graph_servo() :
    nodes = [
        'left_blink', 'left_eye_erect', 'left_eye_level', 'left_eyebrow_erect',"left_eyebrow_level",
        'right_blink', 'right_eye_erect', 'right_eye_level', 'right_eyebrow_erect',"right_eyebrow_level",
        'head_dian', 'head_yao', 'head_bai',
        'mouthUpperUpLeft', 'mouthUpperUpRight', 'mouthLowerDownLeft', 'mouthLowerDownRight',
        'mouthCornerUpLeft', 'mouthCornerUpRight', 'mouthCornerDownLeft', 'mouthCornerDownRight',
        'jawFrontLeft', 'jawFrontRight', 'jawBackLeft', 'jawBackRight'
    ]

    edges = [
        # ====================== Left Eye ======================
        ("left_blink", "left_eye_erect"),
        ("left_blink", "left_eye_level"),
        ("left_eye_erect", "left_eye_level"),
        ("left_eye_erect", "left_eyebrow_erect"),
        ("left_eye_level", "left_eyebrow_level"),
        ("left_eyebrow_erect", "left_eyebrow_level"),

        # ====================== Right Eye ======================
        ("right_blink", "right_eye_erect"),
        ("right_blink", "right_eye_level"),
        ("right_eye_erect", "right_eye_level"),
        ("right_eye_erect", "right_eyebrow_erect"),
        ("right_eye_level", "right_eyebrow_level"),
        ("right_eyebrow_erect", "right_eyebrow_level"),

        # ====================== Cross-Eye Connections ======================
        ("left_blink", "right_blink"),
        ("left_eye_erect", "right_eye_erect"),
        ("left_eye_level", "right_eye_level"),
        ("left_eyebrow_erect", "right_eyebrow_erect"),
        ("left_eyebrow_level", "right_eyebrow_level"),

        # ====================== Head Motion ======================
        ("head_dian", "head_yao"),
        ("head_dian", "head_bai"),
        ("head_yao", "head_bai"),

        # ====================== Upper Lip ======================
        ("mouthUpperUpLeft", "mouthUpperUpRight"),

        # ====================== Lower Lip ======================
        ("mouthLowerDownLeft", "mouthLowerDownRight"),

        # ====================== Lip Corners ======================
        ("mouthCornerUpLeft", "mouthCornerUpRight"),
        ("mouthCornerDownLeft", "mouthCornerDownRight"),

        # Connect upper & corner
        ("mouthUpperUpLeft", "mouthCornerUpLeft"),
        ("mouthUpperUpRight", "mouthCornerUpRight"),

        # Connect lower & corner
        ("mouthLowerDownLeft", "mouthCornerDownLeft"),
        ("mouthLowerDownRight", "mouthCornerDownRight"),

        # ====================== Cross-Lip Symmetry ======================
        ("mouthCornerUpLeft", "mouthCornerDownLeft"),
        ("mouthCornerUpRight", "mouthCornerDownRight"),

        # ====================== Jaw ======================
        ("jawFrontLeft", "jawFrontRight"),
        ("jawBackLeft", "jawBackRight"),
        ("jawFrontLeft", "jawBackLeft"),
        ("jawFrontRight", "jawBackRight"),

        # Lip–Jaw interactions
        ("mouthLowerDownLeft", "jawFrontLeft"),
        ("mouthLowerDownRight", "jawFrontRight"),
        ("mouthCornerDownLeft", "jawBackLeft"),
        ("mouthCornerDownRight", "jawBackRight"),
    ]

    node2id = {name: i for i, name in enumerate(nodes)}
    # edge_index = [[node2id[a], node2id[b]] for (a, b) in edges]
    edge_index = torch.tensor(
        [[node2id[a], node2id[b]] for (a, b) in edges],
        dtype=torch.long
    ).t().contiguous()

    edge_index = torch.cat([edge_index, edge_index.flip(0)], dim=1)
    return edge_index

if __name__ == "__main__":

    bs_index = graph_bs()
    print(bs_index)
    servo_index = graph_servo()
    print(servo_index)


    