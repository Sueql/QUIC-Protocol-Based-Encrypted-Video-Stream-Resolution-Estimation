import os

base_path = 'D:\QUIC\Dataset'  # 绝对路径

for i in range(0, 11143):
    old_name = os.path.join(base_path, f'{i}')    # 文件夹原名：run_xxxxx，排序会出现问题
    new_name = os.path.join(base_path, f'video{i}')
    if os.path.exists(old_name):
        os.rename(old_name, new_name)
        print(f'Renamed {old_name} to {new_name}')
    else:
        print(f'{old_name} does not exist')
