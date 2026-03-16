import os
import pandas as pd
import numpy as np
from pathlib import Path

def extract_features_from_df(df):
    total_playtime = df['real_time'].iloc[-1]
    max_bitrate = df['bitrate'].max()
    video_size_byte = max_bitrate * total_playtime / 8
    avg_packet_size = 1500
    number_packets_video = video_size_byte / avg_packet_size
    fps = 30
    played_frames = total_playtime * fps

    bitrate = df['bitrate'].values
    diff = np.abs(np.diff(bitrate))
    threshold = 0.2 * np.mean(bitrate)
    fmt_switches = np.sum(diff > threshold)

    bins = [0, 200000, 400000, 600000, 800000, 1200000]
    df['bitrate_bin'] = pd.cut(df['bitrate'], bins=bins, labels=False)
    diff_fmts = df['bitrate_bin'].nunique()

    avg_stall = df['avg_stall'].values
    stall_threshold = 0.5
    stall_flags = avg_stall > stall_threshold
    number_stallings = 0
    in_stall = False
    for flag in stall_flags:
        if flag and not in_stall:
            number_stallings += 1
            in_stall = True
        elif not flag:
            in_stall = False

    # 使用 max_bitrate 预测分辨率
    if max_bitrate < 400000:
        resolution = '240p'
    elif max_bitrate < 800000:
        resolution = '480p'
    elif max_bitrate < 1400000:
        resolution = '720p'
    else:
        resolution = '1080p'

    return {
        'video_size_byte': video_size_byte,
        'number_packets_video': number_packets_video,
        'played_frames': played_frames,
        'fmt_switches': fmt_switches,
        'diff_fmts': diff_fmts,
        'number_stallings': number_stallings,
        'total_playtime': total_playtime,
        'resolution': resolution  # resolution放在最后
    }

def split_path_to_levels(path, root_dir, max_levels=5):
    rel_path = os.path.relpath(path, root_dir)
    parts = Path(rel_path).parts[:-1]  # 去除文件名
    levels = {f'level_{i+1}': parts[i] if i < len(parts) else '' for i in range(max_levels)}
    return levels

def main(root_dir='H3B-main', output_csv='summary_features.csv'):
    all_features = []

    for dirpath, dirnames, filenames in os.walk(root_dir):
        for filename in filenames:
            if filename.endswith('.csv'):
                file_path = os.path.join(dirpath, filename)
                try:
                    df = pd.read_csv(file_path)
                    features = extract_features_from_df(df)

                    # 提取目录层级，resolution留在最后
                    levels = split_path_to_levels(file_path, root_dir)
                    file_info = {
                        **levels,
                        **{k: features[k] for k in features if k != 'resolution'},
                        'file_path': file_path,
                        'resolution': features['resolution']
                    }

                    all_features.append(file_info)
                    print(f"Processed: {file_path} | resolution: {features['resolution']}")
                except Exception as e:
                    print(f"Failed to process {file_path} due to {e}")

    summary_df = pd.DataFrame(all_features)
    summary_df.to_csv(output_csv, index=False)
    print(f"Summary saved to {output_csv}")

if __name__ == '__main__':
    main()
