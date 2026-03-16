import tkinter as tk
from tkinter import messagebox
import joblib
import numpy as np
import pandas as pd
import datetime
import numpy as np
import pandas as pd
from tkinter import filedialog
import csv
from datetime import datetime
import openpyxl
from openpyxl.utils import get_column_letter

np.set_printoptions(linewidth=500)

# 加载模型和标准化器
small_model = joblib.load("small_model.joblib")
large_model = joblib.load("large_model.joblib")
scaler = joblib.load("scaler.joblib")
data_overview = pd.read_csv("DataOverview.csv")  # 用于相似样本补全

def convert_stats_conn_column(df, column_name='stats_conn'):
    def convert_val(val):
        if pd.isna(val):
            return 0.0
        try:
            nums = [int(x) for x in str(val).strip('[]').replace(',', ' ').split()]
            return float(sum(nums))
        except:
            return 0.0  # 或者抛异常
    df[column_name] = df[column_name].apply(convert_val)
    return df

# 读取后调用
data_overview = pd.read_csv("DataOverview.csv")
data_overview = convert_stats_conn_column(data_overview, 'stats_conn')

feature_names = [
    'video_size_byte', 'number_packets_video', 'played_frames',
    'total_playtime', 'bw_below_1000', 'fmt_switches', 'diff_fmts',
    'number_stallings', 'stats_conn', 'number_conn'
]

feature_descriptions = {
    'video_size_byte': '视频大小（字节）',
    'number_packets_video': '视频包数量',
    'played_frames': '已播放帧数',
    'total_playtime': '总播放时间（秒）',
    'bw_below_1000': '带宽低于1000的次数',
    'fmt_switches': '格式切换次数',
    'diff_fmts': '不同格式数量',
    'number_stallings': '卡顿次数',
    'stats_conn': '连接状态 [示例：3 2]',
    'number_conn': '连接数量'
}

LOG_FILE = "prediction_log.txt"

def log_operation(input_features, filled_mask, final_pred, used_model, error_msg=None):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"时间: {timestamp}\n")
        f.write("输入特征（None代表未填写，补全后为具体数值）：\n")
        for name, val, filled in zip(feature_names, input_features, filled_mask):
            status = "用户输入" if filled else "自动补全"
            f.write(f"  {name}: {val} ({status})\n")
        if error_msg:
            f.write(f"错误信息: {error_msg}\n")
        else:
            f.write(f"预测结果: {final_pred}\n")
            f.write(f"使用模型: {used_model}\n")
        f.write("-" * 40 + "\n")

def parse_stats_conn(text):
    if not text:
        return None
    try:
        nums = [int(x) for x in text.strip('[]').replace(',', ' ').split()]
        return sum(nums)
    except Exception:
        return None

def predict_resolution():
    try:
        features = []
        filled_mask = []

        for i, fname in enumerate(feature_names):
            val = entries[i].get().strip()
            if val == "":
                features.append(None)
                filled_mask.append(False)
                continue

            if fname == 'stats_conn':
                # stats_conn 不允许负号出现
                if '-' in val:
                    messagebox.showerror("输入错误", f"{fname} 不允许出现负数或负号")
                    return
                val_parsed = parse_stats_conn(val)
                if val_parsed is None or val_parsed < 0:
                    messagebox.showerror("输入错误", f"{fname} 格式错误或包含负数，示例：3 2 或 [3,2]")
                    return
                features.append(float(val_parsed))
            else:
                # 其他字段不允许负数
                try:
                    fval = float(val)
                    if fval < 0:
                        messagebox.showerror("输入错误", f"{fname} 不允许输入负数")
                        return
                    features.append(fval)
                except ValueError:
                    messagebox.showerror("输入错误", f"{fname} 应为数字")
                    return
            filled_mask.append(True)

        filled_features = sum(filled_mask)

        if filled_features == 0:
            messagebox.showerror("输入错误", "请至少填写一个特征值")
            return

        # 增加异常检测的补全过程
        try:
            user_vector = np.array([v if v is not None else 0 for v in features])
            mask_array = np.array(filled_mask)

            partial_df = data_overview[feature_names].copy()
            distances = []

            for _, row in partial_df.iterrows():
                row_values = row.values.astype(float)
                diff = row_values[mask_array] - user_vector[mask_array]
                distance = np.linalg.norm(diff)
                distances.append(distance)

            nearest_idx = np.argmin(distances)
            nearest_sample = partial_df.iloc[nearest_idx]

            for i in range(len(features)):
                if features[i] is None:
                    features[i] = float(nearest_sample[feature_names[i]])
        except Exception as e:
            messagebox.showwarning("补全警告", f"特征补全过程中出错，使用部分填写数据预测。\n错误信息：{e}")
            # 保持原features中None不变，继续后续预测

        print("补全后特征：", features)

        X_raw = np.array(features).reshape(1, -1)
        X_df = pd.DataFrame(X_raw, columns=feature_names)
        X_scaled = scaler.transform(X_df)

        if hasattr(small_model, "predict_proba"):
            proba = small_model.predict_proba(X_scaled)
            confidence = np.max(proba)
            pred_small = small_model.classes_[np.argmax(proba)]

            threshold = 0.95
            if confidence >= threshold:
                final_pred = pred_small
                used_model = f"小模型 (置信度 {confidence:.2f})"
            else:
                pred_large = large_model.predict(X_scaled)[0]
                final_pred = pred_large
                used_model = f"大模型 (小模型置信度 {confidence:.2f})"
        else:
            final_pred = large_model.predict(X_scaled)[0]
            used_model = "小模型无置信度输出，直接使用大模型"

        extra_note = f"\n仅填写 {filled_features}/10 个特征，已自动补全（结果仅供参考）" if filled_features < len(feature_names) else ""
        result_label.config(text=f"预测分辨率：{final_pred}\n使用模型：{used_model}{extra_note}")

        # 记录日志（成功）
        log_operation(features, filled_mask, final_pred, used_model)

    except Exception as e:
        # 记录日志（错误）
        log_operation(features if 'features' in locals() else None,
                      filled_mask if 'filled_mask' in locals() else None,
                      None, None, error_msg=str(e))
        messagebox.showerror("运行错误", f"预测失败，错误信息:\n{e}")
        import traceback
        traceback.print_exc()

def show_feature_importance():
    try:
        if not hasattr(large_model, "feature_importances_"):
            messagebox.showerror("提示", "当前模型不支持特征重要性展示。")
            return

        importances = large_model.feature_importances_
        sorted_idx = np.argsort(importances)[::-1]
        sorted_features = [feature_names[i] for i in sorted_idx]
        sorted_importances = importances[sorted_idx]

        # 格式化显示
        text = "特征重要性（基于随机森林大模型）：\n\n"
        for f, imp in zip(sorted_features, sorted_importances):
            desc = feature_descriptions.get(f, f)
            text += f"{desc} ({f}): {imp:.4f}\n"

        # 弹窗显示
        messagebox.showinfo("特征重要性", text)

    except Exception as e:
        messagebox.showerror("错误", f"获取特征重要性失败:\n{e}")

def clear_inputs():
    for entry in entries:
        entry.delete(0, tk.END)
    result_label.config(text="")  # 清空预测结果区域

def export_predictions():
    try:
        
        # 默认文件名：predictions_年月日_时分秒.xlsx
        default_filename = f"predictions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        # 打开文件选择对话框
        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
            initialfile=default_filename
        )
        
        if not file_path:  # 如果用户取消了选择
            return
            
        # 读取日志文件并解析为结构化数据
        predictions = []
        current_entry = {}
        
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            lines = f.readlines()
            
        for line in lines:
            line = line.strip()
            if line.startswith("时间:"):
                if current_entry:
                    predictions.append(current_entry)
                current_entry = {"时间": line.split(": ")[1]}
            elif line.startswith("  "):  # 特征行
                parts = line.strip().split(": ")
                if len(parts) >= 2:
                    feature_name = parts[0]
                    value_status = parts[1].rsplit(" (", 1)
                    value = value_status[0]
                    status = value_status[1].rstrip(")")
                    current_entry[feature_name] = value
                    current_entry[f"{feature_name}_状态"] = status
            elif line.startswith("预测结果:"):
                current_entry["预测结果"] = line.split(": ")[1]
            elif line.startswith("使用模型:"):
                current_entry["使用模型"] = line.split(": ")[1]
                
        if current_entry:
            predictions.append(current_entry)
            
        # 如果没有数据
        if not predictions:
            messagebox.showwarning("导出警告", "没有可导出的预测记录！")
            return
            
        # 获取所有可能的列
        columns = set()
        for entry in predictions:
            columns.update(entry.keys())
        columns = sorted(list(columns))
        
        # 创建一个新的工作簿和工作表
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "预测记录"
        
        # 写入表头
        for col, header in enumerate(columns, 1):
            ws.cell(row=1, column=col, value=header)
        
        # 写入数据
        for row, entry in enumerate(predictions, 2):
            for col, field in enumerate(columns, 1):
                ws.cell(row=row, column=col, value=entry.get(field, ''))
        
        # 自动调整列宽
        for col in ws.columns:
            max_length = 0
            column = col[0].column_letter  # 获取列字母
            for cell in col:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = (max_length + 2)
            ws.column_dimensions[column].width = adjusted_width
        
        # 保存Excel文件
        wb.save(file_path)
            
        messagebox.showinfo("导出成功", f"预测记录已成功导出到：\n{file_path}")
        
    except Exception as e:
        messagebox.showerror("导出错误", f"导出过程中发生错误：\n{str(e)}")
        
def batch_test_from_summary():
    try:
        # 导入警告处理
        import warnings
        from sklearn.exceptions import DataConversionWarning
        # 忽略特定警告
        warnings.filterwarnings('ignore', category=UserWarning)
        warnings.filterwarnings('ignore', category=DataConversionWarning)

        # 选择文件
        summary_path = filedialog.askopenfilename(
            title="选择 summary_features.csv 文件",
            filetypes=[("CSV 文件", "*.csv"), ("所有文件", "*.*")]
        )
        if not summary_path:
            return

        print("开始读取数据...")
        # 读取数据
        df = pd.read_csv(summary_path)
        data_overview_matrix = data_overview[feature_names].values.astype(float)
        
        # 检查必须列
        if 'resolution' not in df.columns:
            messagebox.showerror("文件错误", "CSV文件必须包含'resolution'列")
            return

        # 记录原始列名
        original_columns = df.columns.tolist()

        # 检查哪些特征存在，哪些需要补全
        existing_features = [f for f in feature_names if f in df.columns]
        missing_features = [f for f in feature_names if f not in df.columns]
        
        print(f"已有特征: {existing_features}")
        print(f"缺失特征: {missing_features}")
        print(f"开始处理 {len(df)} 行数据...")

        # 为缺失特征创建新列
        for f in missing_features:
            df[f] = np.nan

        # 创建特征矩阵
        feature_matrix = np.zeros((len(df), len(feature_names)))
        filled_mask = np.zeros((len(df), len(feature_names)), dtype=bool)

        print("正在预处理数据...")
        # 预处理数据
        for i, fname in enumerate(feature_names):
            if fname in existing_features:
                if fname == 'stats_conn':
                    # 处理 stats_conn 列
                    df[fname] = df[fname].apply(lambda x: float(sum(map(int, str(x).strip('[]').replace(',', ' ').split()))) if pd.notna(x) else np.nan)
                vals = df[fname].values
                feature_matrix[:, i] = np.where(pd.notna(vals), vals, 0)
                filled_mask[:, i] = pd.notna(vals)

        print("开始特征补全和预测...")
        # 批量处理
        predictions = []
        is_correct = []
        
        # 每100行处理一批
        batch_size = 100
        for start_idx in range(0, len(df), batch_size):
            end_idx = min(start_idx + batch_size, len(df))
            print(f"正在处理 {start_idx+1} 到 {end_idx} 行...")
            
            batch_features = feature_matrix[start_idx:end_idx]
            batch_mask = filled_mask[start_idx:end_idx]
            
            # 对批次中的每一行进行处理
            for row_idx in range(len(batch_features)):
                try:
                    current_features = batch_features[row_idx]
                    current_mask = batch_mask[row_idx]

                    if not any(current_mask):  # 如果没有任何有效特征
                        predictions.append("无有效特征")
                        is_correct.append(0)
                        continue

                    # 计算与所有参考样本的距离
                    valid_features = current_mask
                    diff = data_overview_matrix[:, valid_features] - current_features[valid_features]
                    distances = np.linalg.norm(diff, axis=1)
                    nearest_idx = np.argmin(distances)

                    # 补全特征
                    missing_indices = ~current_mask
                    current_features[missing_indices] = data_overview_matrix[nearest_idx, missing_indices]
                    
                    # 更新数据框
                    for i, (feat, is_filled) in enumerate(zip(feature_names, current_mask)):
                        if not is_filled:
                            df.at[start_idx + row_idx, feat] = current_features[i]

                    # 进行预测
                    X_raw = np.array(current_features).reshape(1, -1)
                    X_df = pd.DataFrame(X_raw, columns=feature_names)  # 明确指定特征名称
                    X_scaled = scaler.transform(X_df)

                    if hasattr(small_model, "predict_proba"):
                        proba = small_model.predict_proba(X_scaled)
                        confidence = np.max(proba)
                        pred_small = small_model.classes_[np.argmax(proba)]
                        
                        threshold = 0.95
                        if confidence >= threshold:
                            final_pred = pred_small
                        else:
                            final_pred = large_model.predict(X_scaled)[0]
                    else:
                        final_pred = large_model.predict(X_scaled)[0]

                    predictions.append(final_pred)
                    # 比较预测结果和实际分辨率（不区分大小写）
                    actual_resolution = df.iloc[start_idx + row_idx]['resolution']
                    is_correct.append(1 if str(actual_resolution).lower() == str(final_pred).lower() else 0)

                except Exception as e:
                    print(f"处理第 {start_idx + row_idx + 1} 行时出错: {str(e)}")
                    predictions.append("处理出错")
                    is_correct.append(0)

        print("处理完成，准备保存结果...")
        # 添加预测结果和正确性标记
        df['预测分辨率'] = predictions
        df['是否正确'] = is_correct

        # 计算准确率
        valid_predictions = [i for i, p in enumerate(predictions) if p not in ["处理出错", "无有效特征"]]
        if valid_predictions:
            accuracy = sum([is_correct[i] for i in valid_predictions]) / len(valid_predictions)
        else:
            accuracy = 0

        # 调整列顺序：原始列 + 新特征列 + 预测结果列
        new_columns = original_columns.copy()  # 原始列
        for f in missing_features:  # 新补全的特征列
            if f not in new_columns:
                new_columns.append(f)
        new_columns.extend(['预测分辨率', '是否正确'])  # 结果列
        df = df[new_columns]

        # 保存结果
        save_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV 文件", "*.csv"), ("Excel 文件", "*.xlsx")],
            initialfile=f"enhanced_predictions_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        )
        
        if save_path:
            if save_path.endswith('.xlsx'):
                df.to_excel(save_path, index=False)
            else:
                df.to_csv(save_path, index=False, encoding='utf-8-sig')

            # 显示详细结果
            total_samples = len(df)
            valid_samples = len(valid_predictions)
            correct_predictions = sum(is_correct)
            
            result_text = f"分析完成！\n\n"
            result_text += f"总样本数: {total_samples}\n"
            result_text += f"有效样本数: {valid_samples}\n"
            result_text += f"正确预测数: {correct_predictions}\n"
            result_text += f"准确率: {accuracy*100:.2f}%\n\n"
            result_text += f"已有特征: {', '.join(existing_features)}\n"
            result_text += f"自动补全特征: {', '.join(missing_features)}\n\n"
            result_text += f"结果已保存到:\n{save_path}"
            
            messagebox.showinfo("批量测试完成", result_text)
        
    except Exception as e:
        messagebox.showerror("错误", f"批量测试失败：\n{str(e)}")
        import traceback
        traceback.print_exc()

# 创建窗口
root = tk.Tk()
root.title("QUIC视频流分辨率估计原型系统")
root.geometry("900x650")
root.configure(bg="#fffaf0")  # 设置窗口背景色

# 创建Canvas和垂直滚动条
canvas = tk.Canvas(root, borderwidth=0, background="#fffaf0", height=600)
vscroll = tk.Scrollbar(root, orient="vertical", command=canvas.yview)
canvas.configure(yscrollcommand=vscroll.set)

vscroll.pack(side="right", fill="y")
canvas.pack(side="left", fill="both", expand=True)

# 内容框架
content_frame = tk.Frame(canvas, background="#fffaf0")
canvas.create_window((0, 0), window=content_frame, anchor="nw")

# 绑定滚动区域尺寸变化自动更新滚动区域大小
def on_frame_configure(event):
    canvas.configure(scrollregion=canvas.bbox("all"))
content_frame.bind("<Configure>", on_frame_configure)

# 绑定鼠标滚轮事件
def _on_mousewheel(event):
    canvas.yview_scroll(int(-1*(event.delta/120)), "units")
canvas.bind_all("<MouseWheel>", _on_mousewheel)  # Windows 和大部分系统用

# 样式配置
BUTTON_BG = "#d32f2f"  # 主按钮蓝色
BUTTON_FG = "#fff8e1"
FONT_TITLE = ("微软雅黑", 14, "bold")
FONT_LABEL = ("微软雅黑", 10)
INPUT_BG = "#fff8e1"

# 标题区域
header_frame = tk.Frame(content_frame, bg="#fffaf0")
header_frame.grid(row=0, column=0, columnspan=2, pady=(20,10))

tk.Label(header_frame, 
        text="QUIC视频流分辨率估计系统",
        font=FONT_TITLE,
        bg="#fffaf0",
        fg="#b71c1c").pack(pady=5)

tk.Label(header_frame,
        text="支持部分特征输入，未填写的特征将基于相似样本自动补全",
        font=("微软雅黑", 10),
        bg="#fffaf0",
        fg="#8c6d1f").pack()

# 输入区域
input_frame = tk.Frame(content_frame, bg="#fffaf0")
input_frame.grid(row=1, column=0, padx=30, pady=20, sticky="nsew")

# 创建两列输入框
left_col = tk.Frame(input_frame, bg="#fffaf0")
left_col.grid(row=0, column=0, padx=10)
right_col = tk.Frame(input_frame, bg="#fffaf0")
right_col.grid(row=0, column=1, padx=10)

entries = []
for i, fname in enumerate(feature_names):
    parent = left_col if i < 5 else right_col  # 前5个在左列，后5个在右列
    
    frame = tk.Frame(parent, bg="#fffaf0")
    frame.pack(fill='x', pady=4)
    
    # 标签
    label_text = f"{feature_descriptions[fname]} ({fname})"
    tk.Label(frame, 
            text=label_text,
            font=FONT_LABEL,
            bg="#fffaf0",
            anchor='w').pack(side=tk.LEFT, padx=5)
    
    # 输入框
    entry = tk.Entry(frame, 
                    width=20,
                    bg=INPUT_BG,
                    relief="flat",
                    font=("Arial", 10),
                    highlightthickness=1,
                    highlightcolor="#fbc02d",
                    highlightbackground="#cccccc")
    entry.pack(side=tk.RIGHT)
    entries.append(entry)

# 操作按钮区域
button_frame = tk.Frame(content_frame, bg="#fffaf0")
button_frame.grid(row=2, column=0, pady=15)

# 主要操作按钮
action_btns = [
    ("估计分辨率", predict_resolution),
    ("清空输入", clear_inputs),
    ("显示特征重要性", show_feature_importance),
    ("导出预测记录", export_predictions)
]

for idx, (text, cmd) in enumerate(action_btns):
    btn = tk.Button(button_frame,
                   text=text,
                   command=cmd,
                   bg=BUTTON_BG,
                   fg=BUTTON_FG,
                   activebackground="#b71c1c",
                   activeforeground="#fff8e1",
                   font=("微软雅黑", 10, "bold"),
                   relief="flat",
                   padx=15,
                   pady=5)
    btn.grid(row=0, column=idx, padx=8)
    
test_btn = tk.Button(button_frame,
                     text="批量测试(请上传csv文件)",
                     command=batch_test_from_summary,
                     bg=BUTTON_BG,
                     fg=BUTTON_FG,
                     activebackground="#b71c1c",
                     activeforeground="#fff8e1",
                     font=("微软雅黑", 10, "bold"),
                     relief="flat",
                     padx=15,
                     pady=5)
test_btn.grid(row=1, column=0, columnspan=4, pady=(10, 0))

# 结果展示
result_frame = tk.Frame(content_frame, bg="#fffaf0")
result_frame.grid(row=3, column=0, pady=(10,20))

result_label = tk.Label(result_frame,
                       text="请填写数据后点击按钮进行分辨率预测",
                       font=("微软雅黑", 11),
                       bg="#fffaf0",
                       fg="#b71c1c",
                       wraplength=600)
result_label.pack()


# 帮助信息
help_frame = tk.Frame(content_frame, bg="#fffaf0")
help_frame.grid(row=4, column=0, pady=10)

help_text = """使用说明：
1. 所有字段均为可选，未填字段自动补全
2. stats_conn格式示例：3 2 或 [3,2]
3. 其他字段请输入非负数
4. 系统自动选择最优模型，结果仅供参考"""
tk.Label(help_frame,
        text=help_text,
        justify=tk.LEFT,
        font=("微软雅黑", 9),
        bg="#fffaf0",
        fg="#8d6e63").pack(padx=20)

# 布局配置
content_frame.columnconfigure(0, weight=1)
root.mainloop()