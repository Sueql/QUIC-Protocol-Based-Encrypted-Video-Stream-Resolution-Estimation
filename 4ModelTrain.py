import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
import joblib

def prepare_data_full(df, label_col='main_resolution', return_scaler=False):
    # 仅保留 UDP 且非 TCP 的加密视频流
    df_filtered = df[(df['is_tcp'] == 0) & (df['is_udp'] == 1)].copy()

    # 剔除样本数少于2的类别
    counts = df_filtered[label_col].value_counts()
    valid_classes = counts[counts >= 2].index
    df_filtered = df_filtered[df_filtered[label_col].isin(valid_classes)]

    # 特征选择和编码
    drop_cols = ['folder', 'main_fmt', 'path', label_col]
    drop_cols = [col for col in drop_cols if col in df_filtered.columns]
    X = df_filtered.drop(columns=drop_cols)

    # 编码字符串特征
    for col in X.columns:
        if X[col].dtype == 'object':
            X[col] = X[col].astype(str).apply(lambda x: hash(x) % 10**8)

    y = df_filtered[label_col]

    # 移除常数特征
    constant_features = [col for col in X.columns if X[col].nunique() <= 1]
    if constant_features:
        print(f"[过滤常数特征] 共{len(constant_features)}个特征被剔除: {constant_features}")
        X = X.drop(columns=constant_features)

    # 固定特征集
    selected_features = [
        'video_size_byte', 'number_packets_video', 'played_frames',
        'total_playtime', 'bw_below_1000', 'fmt_switches', 'diff_fmts',
        'number_stallings', 'stats_conn', 'number_conn'
    ]
    existing_features = [f for f in selected_features if f in X.columns]
    X = X[existing_features]

    # 标准化
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    if return_scaler:
        return X_scaled, None, y.values, None, existing_features, scaler
    else:
        return X_scaled, None, y.values, None, existing_features

def train_small_model(X, y):
    print("\n训练小模型（Logistic Regression）...")
    clf = LogisticRegression(max_iter=1000)
    clf.fit(X, y)
    return clf

def train_large_model(X, y):
    print("\n训练大模型（Random Forest）...")
    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X, y)
    return clf

def main():
    df = pd.read_csv('CESHIDataOverview.csv')

    # 准备数据，返回scaler
    X, _, y, _, feature_names, scaler = prepare_data_full(df, return_scaler=True)

    print("\n[使用的固定特征集]：")
    print(feature_names)

    # 模型训练
    small_model = train_small_model(X, y)
    large_model = train_large_model(X, y)

    # 保存模型与scaler
    joblib.dump(small_model, 'small_model.joblib')
    joblib.dump(large_model, 'large_model.joblib')
    joblib.dump(scaler, 'scaler.joblib')

    print("\n模型与Scaler已保存至当前目录：")
    print(" - small_model.joblib")
    print(" - large_model.joblib")
    print(" - scaler.joblib")

if __name__ == '__main__':
    main()
