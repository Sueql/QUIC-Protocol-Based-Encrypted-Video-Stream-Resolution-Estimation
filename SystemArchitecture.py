'''第一版图4-1
import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']  # 用来正常显示中文标签
plt.rcParams['axes.unicode_minus'] = False  # 用来正常显示负号

def create_system_architecture():
    # 创建有向图
    G = nx.DiGraph()
    
    # 添加节点
    modules = {
        'title': 'QUIC视频流分辨率估计系统',
        'data': '数据处理模块',
        'feature': '特征补全模块',
        'model': '模型预测模块',
        'ui': '用户界面模块',
        'log': '日志管理模块'
    }
    
    # 添加主要模块
    for key, value in modules.items():
        G.add_node(value)
    
    # 添加连接
    G.add_edge(modules['data'], modules['feature'])
    G.add_edge(modules['feature'], modules['model'])
    G.add_edge(modules['model'], modules['ui'])
    G.add_edge(modules['ui'], modules['log'])
    
    # 创建图形
    plt.figure(figsize=(15, 10))
    
    # 设置布局
    pos = nx.spring_layout(G)
    
    # 绘制节点
    nx.draw_networkx_nodes(G, pos, 
                          node_color='lightblue',
                          node_size=3000,
                          alpha=0.7)
    
    # 绘制边
    nx.draw_networkx_edges(G, pos,
                          edge_color='gray',
                          arrows=True,
                          arrowsize=20)
    
    # 添加标签
    nx.draw_networkx_labels(G, pos,
                           font_size=10,
                           font_family='SimHei')
    
    # 添加标题
    plt.title('QUIC视频流分辨率估计系统架构图', 
             fontsize=16,
             fontfamily='SimHei',
             pad=20)
    
    # 保存图片
    plt.savefig('system_architecture.png', 
                format='png',
                dpi=300,
                bbox_inches='tight')
    plt.close()

if __name__ == '__main__':
    create_system_architecture()
    '''
    
import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.facecolor'] = 'white'
plt.rcParams['axes.facecolor'] = 'white'
plt.rcParams['savefig.facecolor'] = 'white'

def calculate_optimal_curvature(pos, source, target, all_nodes, node_sizes):
    """计算最优的连线弧度，避免与节点重叠"""
    source_pos = pos[source]
    target_pos = pos[target]
    
    # 计算直线路径
    dx = target_pos[0] - source_pos[0]
    dy = target_pos[1] - source_pos[1]
    
    # 计算连线的中点
    mid_x = (source_pos[0] + target_pos[0]) / 2
    mid_y = (source_pos[1] + target_pos[1]) / 2
    
    # 计算连线的长度
    line_length = np.sqrt(dx**2 + dy**2)
    
    # 初始化最佳弧度
    best_rad = 0
    min_overlap = float('inf')
    
    # 测试不同的弧度
    for rad in np.arange(-0.5, 0.5, 0.1):  # 减小弧度范围
        overlap_score = 0
        
        # 生成弧线上的点进行检测
        t = np.linspace(0, 1, 20)
        curve_x = source_pos[0] * (1-t) + target_pos[0] * t + rad * dy * t * (1-t)
        curve_y = source_pos[1] * (1-t) + target_pos[1] * t - rad * dx * t * (1-t)
        
        # 检查每个点与所有节点的距离
        for x, y in zip(curve_x, curve_y):
            for node in all_nodes:
                if node != source and node != target:
                    node_pos = pos[node]
                    node_size = node_sizes[G.nodes[node]['type']]
                    # 计算点到节点中心的距离
                    dist = np.sqrt((x - node_pos[0])**2 + (y - node_pos[1])**2)
                    # 根据节点大小调整的安全距离
                    safe_distance = np.sqrt(node_size/1000) / 15
                    if dist < safe_distance:
                        overlap_score += (safe_distance - dist)
        
        # 更新最佳弧度
        if overlap_score < min_overlap:
            min_overlap = overlap_score
            best_rad = rad
    
    # 根据连线方向调整弧度
    if dy < 0:  # 如果目标节点在源节点下方
        best_rad = -best_rad
    
    return best_rad

def create_detailed_system_architecture():
    global G
    G = nx.DiGraph()
    
    # 调整模块位置，使布局更紧凑
    modules = {
        'data': {
            'name': '数据处理模块',
            'functions': [
                '数据格式验证',
                '类型转换',
                '特征标准化',
                '异常检测'
            ],
            'pos': (-1.0, 0)
        },
        'feature': {
            'name': '特征补全模块',
            'functions': [
                '相似样本匹配',
                '特征值补全',
                '补全质量验证'
            ],
            'pos': (-0.5, 1.0)
        },
        'model': {
            'name': '模型预测模块',
            'functions': [
                '模型选择',
                '特征向量构建',
                '分辨率预测',
                '置信度评估'
            ],
            'pos': (0, 0)
        },
        'ui': {
            'name': '用户界面模块',
            'functions': [
                '特征输入',
                '结果展示',
                '批量处理',
                '交互控制'
            ],
            'pos': (0.5, 1.0)
        },
        'log': {
            'name': '日志管理模块',
            'functions': [
                '操作记录',
                '结果导出',
                '错误追踪',
                '统计分析'
            ],
            'pos': (1.0, 0)
        }
    }
    
    pos = {}
    
    # 设置节点大小
    node_sizes = {
        'main': 15000,
        'function': 7000
    }
    
    # 添加节点和子功能
    for module_id, module_info in modules.items():
        main_node = f"main_{module_id}"
        G.add_node(main_node, type='main', label=module_info['name'])
        pos[main_node] = module_info['pos']
        
        num_functions = len(module_info['functions'])
        for i, func in enumerate(module_info['functions']):
            func_node = f"func_{module_id}_{i}"
            G.add_node(func_node, type='function', label=func)
            
            angle = 2 * np.pi * i / num_functions + np.pi/num_functions
            r = 0.4  # 减小子节点分布半径
            x = module_info['pos'][0] + r * np.cos(angle)
            y = module_info['pos'][1] + r * np.sin(angle)
            pos[func_node] = (x, y)
            
            G.add_edge(main_node, func_node, type='internal')

    # 优化模块间的连接关系
    module_connections = [
        ('data', 'feature', '特征数据传递'),
        ('feature', 'model', '补全特征集'),
        ('model', 'ui', '预测结果'),
        ('ui', 'log', '操作记录'),
        ('model', 'log', '预测记录')
    ]
    
    # 计算每个连接的最优弧度
    for source, target, label in module_connections:
        source_node = f"main_{source}"
        target_node = f"main_{target}"
        optimal_rad = calculate_optimal_curvature(
            pos, 
            source_node, 
            target_node, 
            G.nodes(), 
            node_sizes
        )
        G.add_edge(source_node, target_node, 
                  type='external', 
                  label=label, 
                  rad=optimal_rad)

    plt.figure(figsize=(20, 16))
    
    main_nodes = [node for node in G.nodes() if G.nodes[node]['type'] == 'main']
    func_nodes = [node for node in G.nodes() if G.nodes[node]['type'] == 'function']
    
    # 绘制主模块节点
    nx.draw_networkx_nodes(G, pos, 
                          nodelist=main_nodes,
                          node_color='#ADD8E6',
                          node_size=node_sizes['main'],
                          alpha=1,
                          edgecolors='#4682B4',
                          linewidths=2)
    
    # 绘制子功能节点
    nx.draw_networkx_nodes(G, pos,
                          nodelist=func_nodes,
                          node_color='#90EE90',
                          node_size=node_sizes['function'],
                          alpha=1,
                          edgecolors='#228B22',
                          linewidths=1)
    
    # 绘制边
    edges_internal = [(u, v) for (u, v, d) in G.edges(data=True) if d['type'] == 'internal']
    edges_external = [(u, v) for (u, v, d) in G.edges(data=True) if d['type'] == 'external']
    
    # 内部连接
    nx.draw_networkx_edges(G, pos,
                          edgelist=edges_internal,
                          edge_color='gray',
                          style='dashed',
                          alpha=0.5,
                          width=1.5,
                          arrowsize=20)
    
    # 外部连接
    for (u, v, d) in G.edges(data=True):
        if d['type'] == 'external':
            nx.draw_networkx_edges(G, pos,
                                 edgelist=[(u, v)],
                                 edge_color='#4169E1',
                                 style='solid',
                                 alpha=0.8,
                                 width=2.5,
                                 arrowsize=25,
                                 connectionstyle=f"arc3,rad={d['rad']}")
    
    # 标签
    labels = nx.get_node_attributes(G, 'label')
    
    # 主模块标签
    main_labels = {node: labels[node] for node in main_nodes}
    nx.draw_networkx_labels(G, pos, main_labels,
                           font_size=20,  # 增大主模块字体
                           font_weight='bold',
                           font_family='SimHei')
    
    # 子功能标签
    func_labels = {node: labels[node] for node in func_nodes}
    nx.draw_networkx_labels(G, pos, func_labels,
                           font_size=14,  # 增大子功能字体
                           font_family='SimHei')
    
    # 边标签
    edge_labels = nx.get_edge_attributes(G, 'label')
    nx.draw_networkx_edge_labels(G, pos, edge_labels,
                            font_size=14,
                            font_family='SimHei',
                            bbox=dict(facecolor='white',
                                    edgecolor='none',
                                    alpha=0.7),
                            label_pos=0.5,        # 0.5表示在边的中间
                            rotate=False)         # 保持文字水平
    
    # 图例
    legend_elements = [
        mpatches.Patch(color='#ADD8E6', alpha=0.7, label='主要模块'),
        mpatches.Patch(color='#90EE90', alpha=0.6, label='子功能'),
        mpatches.Patch(color='#4169E1', alpha=0.8, label='模块间交互'),
        mpatches.Patch(color='gray', alpha=0.5, label='内部功能关联')
    ]
    plt.legend(handles=legend_elements,
              loc='upper right',
              fontsize=16,  # 增大图例字体
              title='图例',
              title_fontsize=16,
              bbox_to_anchor=(1.1, 1.1))
    
    plt.title('QUIC视频流分辨率估计系统详细架构图', 
             fontsize=24,  # 增大标题字体
             fontweight='bold',
             fontfamily='SimHei',
             pad=20)
    
    plt.axis('off')
    plt.tight_layout()
    
    plt.savefig('detailed_system_architecture.png', 
                format='png',
                dpi=300,
                bbox_inches='tight',
                pad_inches=0.5)
    plt.close()

if __name__ == '__main__':
    create_detailed_system_architecture()