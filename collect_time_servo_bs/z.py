    

import numpy as np
import random   


if __name__ == "__main__":
    #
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
    servo_dic = np.array([[s1, s2, s3] 
                    # for x in np.linspace(0, 1, 11)
                    # for y in np.linspace(0, 1, 11)
                    # for z in np.linspace(0, 1, 11)])
                    # for s1 in np.linspace(0.2, 1, 9)
                    # for s2 in np.linspace(0.1, 1, 10)
                    # for s3 in np.linspace(0, 0.9, 10)])              
                    for s1 in np.linspace(0.3, 1, 5)
                    for s2 in np.linspace(0.1, 1, 19)
                    for s3 in np.linspace(0, 0.9, 19)])  
    
    servo_list = ['left_blink', 'left_eye_erect', 'left_eye_level', 'left_eyebrow_erect',"left_eyebrow_level",
        'right_blink', 'right_eye_erect', 'right_eye_level', 'right_eyebrow_erect',"right_eyebrow_level",
        'head_dian', 'head_yao', 'head_bai',
        'mouthUpperUpLeft', 'mouthUpperUpRight', 'mouthLowerDownLeft', 'mouthLowerDownRight',
        'mouthCornerUpLeft', 'mouthCornerUpRight', 'mouthCornerDownLeft', 'mouthCornerDownRight',
        'jawFrontLeft', 'jawFrontRight', 'jawBackLeft', 'jawBackRight'  ]
    servo_dic = np.array([[left_blink, left_eye_erect, left_eye_level, left_eyebrow_erect, left_eyebrow_level, 
                    right_blink, right_eye_erect, right_eye_level, right_eyebrow_erect, right_eyebrow_level, 
                    head_dian, head_yao, head_bai, 
                    mouthUpperUpLeft, mouthUpperUpRight, mouthLowerDownLeft, mouthLowerDownRight, 
                    mouthCornerUpLeft, mouthCornerUpRight, mouthCornerDownLeft, mouthCornerDownRight,
                    jawFrontLeft, jawFrontRight, jawBackLeft, jawBackRight] 
                    for left_blink in np.linspace(0, 1, 20)
                    for left_eye_erect in np.linspace(0, 1, 20)
                    for left_eye_level in np.linspace(0, 1, 20)
                    for left_eyebrow_erect in np.linspace(0, 1, 20)
                    for left_eyebrow_level in np.linspace(0, 1, 20)
                    for right_blink in np.linspace(0, 1, 20)
                    for right_eye_erect in np.linspace(0, 1, 20)
                    for right_eye_level in np.linspace(0, 1, 20)
                    for right_eyebrow_erect in np.linspace(0, 1, 20)
                    for right_eyebrow_level in np.linspace(0, 1, 20)
                    for head_dian in np.linspace(0, 1, 20)
                    for head_yao in np.linspace(0, 1, 20)
                    for head_bai in np.linspace(0, 1, 20)
                    for mouthUpperUpLeft in np.linspace(0, 1, 20)
                    for mouthUpperUpRight in np.linspace(0, 1, 20)
                    for mouthLowerDownLeft in np.linspace(0, 1, 20)
                    for mouthLowerDownRight in np.linspace(0, 1, 20)
                    for mouthCornerUpLeft in np.linspace(0, 1, 20)
                    for mouthCornerUpRight in np.linspace(0, 1, 20)
                    for mouthCornerDownLeft in np.linspace(0, 1, 20)
                    for mouthCornerDownRight in np.linspace(0, 1, 20)
                    for jawFrontLeft in np.linspace(0, 1, 20)
                    for jawFrontRight in np.linspace(0, 1, 20)
                    for jawBackLeft in np.linspace(0, 1, 20)
                    for jawBackRight in np.linspace(0, 1, 20)])  



    for servo_name in servo_list:
        # print(servo_name, ',')
        # print('for s2 in np.linspace(0, 1, 20)')
        print(f'for {servo_name} in np.linspace(0, 1, 20)')

    # print(servo_name for servo_name in servo_list)
    
    '''
    left_blink, left_eye_erect, left_eye_level, left_eyebrow_erect, left_eyebrow_level, 
    right_blink, right_eye_erect, right_eye_level, right_eyebrow_erect, right_eyebrow_level, 
    head_dian, head_yao, head_bai, 
    mouthUpperUpLeft, mouthUpperUpRight, mouthLowerDownLeft, mouthLowerDownRight, 
    mouthCornerUpLeft, mouthCornerUpRight, mouthCornerDownLeft, mouthCornerDownRight,
    jawFrontLeft, jawFrontRight, jawBackLeft, jawBackRight 
    '''