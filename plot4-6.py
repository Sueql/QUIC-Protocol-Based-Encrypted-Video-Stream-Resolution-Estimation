import turtle
import math

# 设置窗口
screen = turtle.Screen()
screen.title("系统工作流程图")
screen.setup(1000, 700)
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
    
    t.penup()
    t.goto(start_x, start_y)
    t.setheading(angle_deg)
    t.pendown()
    t.forward(length - 10)
    
    t.right(150)
    t.forward(10)
    t.backward(10)
    t.left(300)
    t.forward(10)
    
    if text:
        t.penup()
        mid_x = start_x + dx * 0.5
        mid_y = start_y + dy * 0.5
        perp_angle = angle + math.pi/2
        offset = 15
        
        if text_pos == "left":
            text_x = mid_x + offset * math.cos(perp_angle)
            text_y = mid_y + offset * math.sin(perp_angle)
        elif text_pos == "right":
            text_x = mid_x - offset * math.cos(perp_angle)
            text_y = mid_y - offset * math.sin(perp_angle)
        
        t.goto(text_x, text_y)
        t.write(text, align="center", font=("Arial", 9, "normal"))

# 定义节点
nodes = [
    {"x": 0, "y": 250, "text": "开始"},
    {"x": 0, "y": 180, "text": "用户输入特征"},
    {"x": -200, "y": 180, "text": "加载模型和\n标准化器"},
    {"x": 0, "y": 110, "text": "特征验证和补全"},
    {"x": 0, "y": 40, "text": "特征标准化"},
    {"x": 0, "y": -30, "text": "小模型预测"},
    {"x": 0, "y": -100, "text": "置信度是否\n>=0.95?"},
    {"x": -150, "y": -170, "text": "使用大模型\n预测"},
    {"x": 150, "y": -170, "text": "使用小模型\n预测结果"},
    {"x": 0, "y": -240, "text": "显示预测结果"},
    {"x": 0, "y": -310, "text": "记录预测日志"},
    {"x": 0, "y": -380, "text": "结束"}
]

# 绘制所有框
for node in nodes:
    draw_box(node["x"], node["y"], 120, 40, node["text"], "black")

# 绘制连接线
# 开始到输入和加载模型
draw_arrow(nodes[0]["x"], nodes[0]["y"]-20, nodes[1]["x"], nodes[1]["y"]+20)
draw_arrow(nodes[0]["x"], nodes[0]["y"]-20, nodes[2]["x"], nodes[2]["y"]+20)

# 输入和加载模型到特征验证
draw_arrow(nodes[1]["x"], nodes[1]["y"]-20, nodes[3]["x"], nodes[3]["y"]+20)
draw_arrow(nodes[2]["x"]+60, nodes[2]["y"]-20, nodes[3]["x"]-60, nodes[3]["y"]+20)

# 主流程垂直连接
for i in range(3, 6):
    draw_arrow(nodes[i]["x"], nodes[i]["y"]-20, nodes[i+1]["x"], nodes[i+1]["y"]+20)

# 置信度判断分支
draw_arrow(nodes[6]["x"]-60, nodes[6]["y"]-20, nodes[7]["x"], nodes[7]["y"]+20, "否", text_pos="right")
draw_arrow(nodes[6]["x"]+60, nodes[6]["y"]-20, nodes[8]["x"], nodes[8]["y"]+20, "是", text_pos="left")

# 预测结果合并
draw_arrow(nodes[7]["x"]+60, nodes[7]["y"]-20, nodes[9]["x"]-60, nodes[9]["y"]+20)
draw_arrow(nodes[8]["x"]-60, nodes[8]["y"]-20, nodes[9]["x"]+60, nodes[9]["y"]+20)

# 最后的流程
draw_arrow(nodes[9]["x"], nodes[9]["y"]-20, nodes[10]["x"], nodes[10]["y"]+20)
draw_arrow(nodes[10]["x"], nodes[10]["y"]-20, nodes[11]["x"], nodes[11]["y"]+20)

# 添加标题
t.penup()
t.goto(0, 300)
t.write("系统工作流程图", align="center", font=("Arial", 16, "bold"))

# 保持窗口打开
screen.mainloop()