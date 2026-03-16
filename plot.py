import matplotlib.pyplot as plt
import matplotlib.patches as patches

def create_system_architecture():
    # 设置中文字体
    plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'SimSun']  # 按优先级尝试字体
    plt.rcParams['axes.unicode_minus'] = False
    
    # 创建图形和坐标轴
    fig, ax = plt.subplots(figsize=(12, 15))
    
    # 设置背景色为白色
    ax.set_facecolor('white')
    
    # 移除坐标轴
    ax.set_xticks([])
    ax.set_yticks([])
    
    # 定义模块的位置和大小
    modules = {
        '用户界面模块': (0.1, 0.8, 0.8, 0.15),
        '数据处理模块': (0.1, 0.6, 0.8, 0.15),
        '特征补全模块': (0.1, 0.4, 0.8, 0.15),
        '模型预测模块': (0.1, 0.2, 0.8, 0.15),
        '日志管理模块': (0.1, 0.0, 0.8, 0.15)
    }
    
    # 定义子模块
    submodules = {
        '用户界面模块': ['特征输入区域', '操作按钮', '结果显示区', '帮助信息区'],
        '数据处理模块': ['格式验证转换', '有效性检查', '特征标准化'],
        '特征补全模块': ['相似度计算', '特征补全算法', '异常检测机制'],
        '模型预测模块': ['小模型(LR)', '置信度评估', '大模型(RF)'],
        '日志管理模块': ['预测记录', '结果导出', '错误处理', '统计分析']
    }
    
    # 绘制模块和子模块
    for module, (x, y, w, h) in modules.items():
        # 绘制主模块框
        main_box = patches.Rectangle((x, y), w, h, facecolor='lightgray', 
                                   edgecolor='black', alpha=0.3)
        ax.add_patch(main_box)
        
        # 添加模块标题
        ax.text(x + 0.02, y + h - 0.02, module, fontsize=12, fontweight='bold')
        
        # 绘制子模块
        sub_count = len(submodules[module])
        sub_width = w / sub_count
        for i, submodule in enumerate(submodules[module]):
            sub_x = x + i * sub_width + 0.02
            sub_y = y + 0.03
            sub_box = patches.Rectangle((sub_x, sub_y), sub_width - 0.04, h * 0.6,
                                      facecolor='white', edgecolor='black')
            ax.add_patch(sub_box)
            # 添加子模块文字
            ax.text(sub_x + sub_width/2 - 0.04, sub_y + h*0.3, submodule,
                   fontsize=10, ha='center', va='center')
    
    # 添加模块间的箭头
    arrow_props = dict(arrowstyle='->', connectionstyle='arc3,rad=0',
                      color='black', lw=1)
    
    for i in range(len(modules) - 1):
        y_start = list(modules.values())[i][1]
        y_end = list(modules.values())[i+1][1] + modules[list(modules.keys())[i+1]][3]
        ax.annotate('', xy=(0.5, y_start), xytext=(0.5, y_end),
                   arrowprops=arrow_props)
    
    # 设置图形边界
    ax.set_xlim(0, 1)
    ax.set_ylim(-0.1, 1)
    
    # 保存图形
    plt.savefig('system_architecture.png', dpi=300, bbox_inches='tight')
    plt.close()

if __name__ == '__main__':
    create_system_architecture()