import pandas as pd
import numpy as np
import joblib
from sklearn.metrics import classification_report, accuracy_score
import matplotlib.pyplot as plt
import seaborn as sns

# 1. 数据预处理（与训练一致）
def prepare_data_for_testing(df, scaler, label_col='main_resolution'):
    df_filtered = df[(df['is_tcp'] == 0) & (df['is_udp'] == 1)].copy()

    # 只保留样本数>=2的类别
    counts = df_filtered[label_col].value_counts()
    valid_classes = counts[counts >= 2].index
    df_filtered = df_filtered[df_filtered[label_col].isin(valid_classes)]

    # 特征处理
    drop_cols = ['folder', 'main_fmt', 'path', label_col]
    drop_cols = [col for col in drop_cols if col in df_filtered.columns]
    X = df_filtered.drop(columns=drop_cols)

    for col in X.columns:
        if X[col].dtype == 'object':
            X[col] = X[col].astype(str).apply(lambda x: hash(x) % 10**8)

    # 移除常数特征
    constant_features = [col for col in X.columns if X[col].nunique() <= 1]
    if constant_features:
        X = X.drop(columns=constant_features)

    selected_features = [
        'video_size_byte', 'number_packets_video', 'played_frames',
        'total_playtime', 'bw_below_1000', 'fmt_switches', 'diff_fmts',
        'number_stallings', 'stats_conn', 'number_conn'
    ]
    existing_features = [f for f in selected_features if f in X.columns]
    X = X[existing_features]

    X_scaled = scaler.transform(X)
    y = df_filtered[label_col].values
    return X_scaled, y, existing_features

# 2. 协同推理
def evaluate_with_ensemble(small_model, large_model, X, y):
    small_proba = small_model.predict_proba(X)
    small_conf = np.max(small_proba, axis=1)
    small_pred_indices = np.argmax(small_proba, axis=1)
    classes = small_model.classes_
    small_pred = np.array([classes[i] for i in small_pred_indices])

    threshold = 0.95
    confident_mask = small_conf >= threshold

    final_preds = list(small_pred[confident_mask])
    final_truth = list(y[confident_mask])

    if not all(confident_mask):
        print(f"\n小模型低置信度样本数: {np.sum(~confident_mask)}，调用大模型...")
        large_pred = large_model.predict(X[~confident_mask])
        final_preds += list(large_pred)
        final_truth += list(y[~confident_mask])
    else:
        print("\n所有测试样本小模型置信度足够，无需调用大模型")

    acc = accuracy_score(final_truth, final_preds)
    print(f"\n[协同模型准确率] {acc:.4f}")
    print("\n[分类报告]")
    print(classification_report(final_truth, final_preds))

# 4. 主函数入口
def main():
    # 加载模型与scaler
    small_model = joblib.load('small_model.joblib')
    large_model = joblib.load('large_model.joblib')
    scaler = joblib.load('scaler.joblib')

    # 读取并准备测试数据
    df = pd.read_csv('CESHIDataOverview.csv')
    X, y, feature_names = prepare_data_for_testing(df, scaler)

    print("[使用的特征]：")
    print(feature_names)

    # 协同模型评估
    evaluate_with_ensemble(small_model, large_model, X, y)

if __name__ == '__main__':
    main()
