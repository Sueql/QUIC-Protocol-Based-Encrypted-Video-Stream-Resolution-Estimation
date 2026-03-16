import turtle
import math

# 设置窗口
screen = turtle.Screen()
screen.title("特征补全流程图")
screen.setup(900, 700)  # 减小窗口大小
screen.bgcolor("white")

# 创建画笔
t = turtle.Turtle()
t.speed(0)
t.hideturtle()

def draw_box(x, y, width, height, text, color="black"):
    t.pencolor(color)
    t.pensize(2)
    
    t.penup()
    t.goto(x - width/2, y - height/2)
    t.pendown()
    
    for _ in range(2):
        t.forward(width)
        t.circle(8, 90)
        t.forward(height - 16)
        t.circle(8, 90)
    
    t.penup()
    lines = text.split('\n')
    line_height = 15
    start_y = y + (len(lines) * line_height) / 2 - line_height
    
    for line in lines:
        t.goto(x, start_y)
        t.pencolor("black")
        t.write(line, align="center", font=("Arial", 9, "normal"))
        start_y -= line_height

def draw_arrow(start_x, start_y, end_x, end_y, text="", color="black", text_pos="top"):
    t.pencolor(color)
    t.pensize(2)
    
    dx = end_x - start_x
    dy = end_y - start_y
    angle = math.atan2(dy, dx)
    angle_deg = math.degrees(angle)
    length = math.sqrt(dx**2 + dy**2)
    
    # 画箭头主体
    t.penup()
    t.goto(start_x, start_y)
    t.setheading(angle_deg)
    t.pendown()
    t.forward(length - 10)
    
    # 画箭头
    t.right(150)
    t.forward(10)
    t.backward(10)
    t.left(300)
    t.forward(10)
    
    # 写文字（移到箭头旁边）
    if text:
        t.penup()
        mid_x = start_x + dx * 0.5
        mid_y = start_y + dy * 0.5
        
        # 计算垂直于箭头方向的偏移
        perp_angle = angle + math.pi/2
        offset = 15  # 文字偏移距离
        
        if text_pos == "left":
            text_x = mid_x + offset * math.cos(perp_angle)
            text_y = mid_y + offset * math.sin(perp_angle)
        elif text_pos == "right":
            text_x = mid_x - offset * math.cos(perp_angle)
            text_y = mid_y - offset * math.sin(perp_angle)
        
        t.goto(text_x, text_y)
        t.write(text, align="center", font=("Arial", 9, "normal"))

# 定义节点位置（减小间距）
nodes = [
    {"x": 0, "y": 280, "text": "用户输入特征"},
    {"x": 0, "y": 220, "text": "检查特征类型"},
    {"x": 0, "y": 160, "text": "是否为\nstats_conn?"},
    {"x": -150, "y": 100, "text": "解析stats_conn\n格式"},
    {"x": 150, "y": 100, "text": "验证非负数"},
    {"x": 0, "y": 40, "text": "是否至少填写\n一个特征?"},
    {"x": -150, "y": -20, "text": "返回错误"},
    {"x": 0, "y": -80, "text": "计算已填写特征\n维度上的距离"},
    {"x": 0, "y": -140, "text": "找到距离\n最小的样本"},
    {"x": 0, "y": -200, "text": "使用相似样本\n补全缺失特征"},
    {"x": 0, "y": -260, "text": "是否发生异常?"},
    {"x": -150, "y": -320, "text": "记录错误信息"},
    {"x": 150, "y": -320, "text": "返回补全后的\n特征列表"}
]

# 绘制所有框
for node in nodes:
    draw_box(node["x"], node["y"], 130, 40, node["text"], "black")

# 绘制连接线
# 主流程垂直连接
draw_arrow(nodes[0]["x"], nodes[0]["y"]-20, nodes[1]["x"], nodes[1]["y"]+20)
draw_arrow(nodes[1]["x"], nodes[1]["y"]-20, nodes[2]["x"], nodes[2]["y"]+20)

# stats_conn分支
draw_arrow(nodes[2]["x"]-65, nodes[2]["y"]-20, nodes[3]["x"], nodes[3]["y"]+20, "是", text_pos="right")
draw_arrow(nodes[2]["x"]+65, nodes[2]["y"]-20, nodes[4]["x"], nodes[4]["y"]+20, "否", text_pos="left")

# 合并回主流程
draw_arrow(nodes[3]["x"]+65, nodes[3]["y"]-20, nodes[5]["x"]-65, nodes[5]["y"]+20)
draw_arrow(nodes[4]["x"]-65, nodes[4]["y"]-20, nodes[5]["x"]+65, nodes[5]["y"]+20)

# 是否至少填写一个特征分支
draw_arrow(nodes[5]["x"]-65, nodes[5]["y"]-20, nodes[6]["x"], nodes[6]["y"]+20, "否", text_pos="right")
draw_arrow(nodes[5]["x"], nodes[5]["y"]-20, nodes[7]["x"], nodes[7]["y"]+20, "是", text_pos="right")

# 继续主流程
draw_arrow(nodes[7]["x"], nodes[7]["y"]-20, nodes[8]["x"], nodes[8]["y"]+20)
draw_arrow(nodes[8]["x"], nodes[8]["y"]-20, nodes[9]["x"], nodes[9]["y"]+20)
draw_arrow(nodes[9]["x"], nodes[9]["y"]-20, nodes[10]["x"], nodes[10]["y"]+20)

# 最后的分支
draw_arrow(nodes[10]["x"]-65, nodes[10]["y"]-20, nodes[11]["x"], nodes[11]["y"]+20, "是", text_pos="right")
draw_arrow(nodes[10]["x"]+65, nodes[10]["y"]-20, nodes[12]["x"], nodes[12]["y"]+20, "否", text_pos="left")

# 添加标题
t.penup()
t.goto(0, 320)
t.write("特征补全流程图", align="center", font=("Arial", 16, "bold"))

# 保持窗口打开
screen.mainloop()
