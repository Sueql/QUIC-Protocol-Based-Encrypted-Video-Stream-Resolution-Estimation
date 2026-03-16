# 分辨率标定+特征构造+特征提取（特征工程）

try:
    from IPython import get_ipython
    get_ipython().magic('clear')
    get_ipython().magic('reset -f')
except:
    pass


from ast import Import
import os
from glob import glob
from datetime import datetime
import warnings
import pandas as pd
import numpy as np
import math
import matplotlib.pyplot as plt
import json
from pathlib import Path
import warnings

inputpath = './Dataset'
inputfilenames = 'bw_settings.csv'   # 要找的文件名


# 找到所有符合条件的bw_settings.csv，递归遍历
all_files = [file    
             for path, subdir, files in os.walk(inputpath)
             for file in glob(os.path.join(path, inputfilenames))]


'''
# 测试用例1：遍历 inputpath 目录，找到第一个包含匹配文件的目录，收集该目录下所有匹配的文件。
all_files = []  # 初始化为空

for path, subdir, files in os.walk(inputpath):
    matched = glob(os.path.join(path, inputfilenames))
    if matched:
        all_files = matched
        print(f"找到匹配文件，测试用例结束。")
        break

if not all_files:
    raise FileNotFoundError("未在 Dataset 中找到任何 bw_settings.csv 文件。")

'''


'''
# 测试用例2：指定只测试 video1 到 video10 目录下的 bw_settings.csv 文件。
all_files = []
for i in range(1, 50):
    target_dir = os.path.join(inputpath, f"video{i}")
    candidate = os.path.join(target_dir, inputfilenames)
    if os.path.exists(candidate):
        all_files.append(candidate)

if not all_files:
    raise FileNotFoundError("未在 Dataset 的 video1 到 video10 中找到任何 bw_settings.csv 文件。")
else:
    print(f"已找到 {len(all_files)} 个 bw_settings.csv 文件用于测试。")
    
'''


# 初始化统计数组
number_bw_changes = np.zeros(len(all_files))
bw_small = np.zeros(len(all_files))
bw_large = np.zeros(len(all_files))
below_500 = np.zeros(len(all_files))
below_1000 = np.zeros(len(all_files))
below_10000 = np.zeros(len(all_files))
above_10000 = np.zeros(len(all_files))

total_flows = np.zeros(len(all_files))
total_packets = np.zeros(len(all_files))

video_flows = np.zeros(len(all_files))
video_size = np.zeros(len(all_files))
number_packets_video = np.zeros(len(all_files))
tcp = np.zeros(len(all_files))
udp = np.zeros(len(all_files))

stats_cbrver = []
stats_cosver = []
stats_conn = []
number_conn = np.zeros(len(all_files))

stats_bat = []

videos = []
fmt_switches = np.zeros(len(all_files))
diff_fmts = np.zeros(len(all_files))
fps = []
diff_fps = np.zeros(len(all_files))
dropped_frames = np.zeros(len(all_files))
played_frames = np.zeros(len(all_files))
total_playtime = np.zeros(len(all_files))
number_stallings=np.zeros(len(all_files))
buffer_filled = np.zeros(len(all_files))

main_fmt = np.zeros(len(all_files))               # 最常出现的fmt值（itag code）
main_resolution = [''] * len(all_files)           # 最常出现的分辨率（主分辨率）


# 从fmt到分辨率的映射字典
fmt_to_resolution = {
    133: "240p",
    134: "360p",
    135: "480p",
    136: "720p",
    137: "1080p",
    138: "2160p",
    160: "144p",
    167: "360p",
    168: "480p",
    169: "1080p",
    218: "480p",
    219: "144p",
    242: "240p",
    243: "360p",
    244: "480p",
    245: "480p",
    246: "480p",
    247: "720p",
    248: "1080p",
    264: "1440p",
    266: "2160p",
    271: "1440p",
    272: "4320p",
    278: "144p",
    298: "720p",
    299: "1080p",
    302: "720p",
    303: "1080p",
    308: "1440p",
    313: "2160p",
    315: "2160p",
    330: "144p",
    331: "240p",
    332: "360p",
    333: "480p",
    334: "720p",
    335: "1080p",
    336: "1440p",
    337: "2160p"
}


# i=0
for i in range(len(all_files)):
    print(i/len(all_files))   # 打印进度，方便知道处理到哪了
    bw_file = all_files[i]
    folder_name = os.path.basename(os.path.dirname(bw_file))  # 获取文件夹名
    all_traffic = all_files[i].replace("bw_settings", "all_network_traffic")
    all_video_traffic = all_files[i].replace("bw_settings", "video_traffic")
    all_stats_for_nerds = all_files[i].replace("bw_settings", "stats_for_nerds")
    all_application_data = all_files[i].replace("bw_settings", "application_data")
    
    # 读带宽变化文件，统计带宽相关指标
    curr_file_bw = pd.read_csv(bw_file)
    number_bw_changes[i] = len(curr_file_bw['bandwidth'])-1
    bw_small[i] = np.min(curr_file_bw['bandwidth'])
    bw_large[i] = np.max(curr_file_bw['bandwidth'])
    below_500[i] = np.sum(curr_file_bw['bandwidth'] <= 500)
    below_1000[i] = np.sum(curr_file_bw['bandwidth'] <= 1000)   # 十大特征
    below_10000[i] = np.sum(curr_file_bw['bandwidth'] <= 10000)
    above_10000[i] = np.sum(curr_file_bw['bandwidth'] > 10000)
    
    # 读所有网络流量，统计流和包数
    curr_file_all_nw = pd.read_csv(all_traffic)
    total_flows[i] = np.size(curr_file_all_nw['ipSrc'].unique())
    total_packets[i] = np.size(curr_file_all_nw['ipSrc'])
    

    # 读视频流量，统计视频相关信息和协议类型
    curr_file_video = pd.read_csv(all_video_traffic)
    video_flows[i] = np.size(curr_file_video['ipSrc'].unique())
    video_size[i] = np.sum(curr_file_video['udpLen']) + np.sum(curr_file_video['tcpLen'])    # 十大特征
    number_packets_video[i] = np.size(curr_file_video['ipSrc'])   # 十大特征
    protocols = curr_file_video['payloadProtocolNumber'].unique()
    if np.size(protocols) == 2:
        tcp[i] = 1
        udp[i] = 1
    elif protocols == 17:
        udp[i] = 1
    else:
        tcp[i] = 1
        
    curr_file_stats = pd.read_csv(all_stats_for_nerds)
    
    stats_cbrver.append(curr_file_stats['cbrver'].unique().tolist())
    stats_cosver.append(curr_file_stats['cosver'].unique().tolist())
    stats_conn.append(curr_file_stats['conn'].unique())            # 十大特征
    number_conn[i] = np.size(curr_file_stats['conn'].unique())     # 十大特征
    stats_bat.append(curr_file_stats['bat'].unique().tolist())
    
    
    # 读应用层数据，提取视频id、格式、帧率等关键指标
    curr_file_application = pd.read_csv(all_application_data)
    
    '''
    # 捕获警告，输出触发警告的文件夹的名字
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")  # 捕获所有警告

        # 调用可能出警告的代码
        timestamp = pd.to_datetime(curr_file_application['timestamp']).dt.tz_localize(None)

        # 如果捕获到了警告
        if len(w) > 0:
            print(f"Warning occurred in folder: {folder_name}")
            for warn in w:
                print(f"  Warning message: {warn.message}")

    total_playtime[i] = (timestamp[timestamp.size-1]-timestamp[0]).total_seconds()
    '''

    videos.append(curr_file_application['videoid'].unique().tolist()[0])
    diff_fmts[i] = np.size(curr_file_application['fmt'].unique())   # 十大特征
    fmt_switches[i] = np.sum(curr_file_application['qc'])   # 十大特征

    # 提取主fmt与主分辨率
    if 'fmt' in curr_file_application.columns and not curr_file_application['fmt'].empty:
        most_common_fmt = curr_file_application['fmt'].mode()[0]
        main_fmt[i] = most_common_fmt
        main_resolution[i] = fmt_to_resolution.get(int(most_common_fmt), 'unknown')
    else:
        main_fmt[i] = -1
        main_resolution[i] = 'unknown'

    diff_fps[i] = len(curr_file_application['fps'].unique())
    fps.append(curr_file_application['fps'].unique()[0])
    dropped_frames[i] = np.max(curr_file_application['droppedFrames'])
    played_frames[i] = np.max(curr_file_application['playedFrames'])        # 计算总播放时长（秒） # 十大特征
    timestamp = pd.to_datetime(curr_file_application['timestamp']).dt.tz_localize(None)     # 警告：Could not infer format, so each element will be parsed individually, falling back to dateutil. To ensure parsing is consistent and as-expected, please specify a format.   # 十大特征
    total_playtime[i] = (timestamp[timestamp.size-1]-timestamp[0]).total_seconds()
    
    # 统计卡顿次数，phase字段里有 'stalling' 标记
    if(np.size(np.where(curr_file_application['phase']=='stalling')) > 0):
        number_stallings[i] = np.size(np.where(np.diff(np.where(curr_file_application['phase']=='stalling'))>1)) + 1   # 十大特征
    else:
        number_stallings[i] = 0
    
    if (np.size(np.where(curr_file_application['phase']=='steady')) > 0):
        buffer_filled[i] = 1   #  buffer_filled = 1 不可取
    else:
        buffer_filled[i] = 0   # 同上
 
        
'''
paths = []
for i in range(len(all_files)):
    paths.append(all_files[i].split('/')[6])     # 报错: list index out of range
'''

paths = []
for file in all_files:
    folder_name = os.path.basename(os.path.dirname(file))  # 获取该文件上级文件夹名
    paths.append(folder_name)
    

 # 把所有指标整合成一个DataFrame
output = pd.DataFrame({'folder': paths,
                       'is_tcp': tcp,
                       'is_udp': udp,
                       'main_fmt': main_fmt,
                       'main_resolution': main_resolution,
                       'bw_changes': number_bw_changes, 
                       'lowest_bw': bw_small, 
                       'largest_bw': bw_large,
                       'bw_below_500':below_500,
                       'bw_below_1000':below_1000,
                       'bw_below_10000':below_10000,
                       'bw_above_10000': above_10000,
                       'number_total_flows': total_flows,
                       'video_size_byte': video_size,
                       'number_packets_video': number_packets_video,
                       'stats_cbrver': stats_cbrver,
                       'stats_cosver': stats_cosver,
                       'stats_conn': stats_conn,
                       'number_conn': number_conn,
                       'stats_bat': stats_bat,
                       'diff_fmts': diff_fmts,
                       'fmt_switches': fmt_switches,
                       'diff_fps':diff_fps,
                       'fps': fps,
                       'dropped_frames': dropped_frames,
                       'played_frames': played_frames,
                       'total_playtime':total_playtime,
                       'number_stallings': number_stallings,
                       'buffer_filled': buffer_filled})

# 提取文件夹名中video后面的数字用于排序
output['folder_num'] = output['folder'].str.extract(r'video(\d+)').astype(int)
output = output.sort_values(by='folder_num').drop(columns='folder_num').reset_index(drop=True)


output.to_csv('DataOverview.csv', index=False)

# 测试用例：
# output.to_csv('DataOverviewTest.csv', index=False)
