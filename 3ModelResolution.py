import os
import warnings
import sys
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, accuracy_score
from sklearn.preprocessing import StandardScaler
from sklearn.feature_selection import SelectKBest, f_classif
import matplotlib.pyplot as plt
import seaborn as sns

# (1) 预处理数据函数
def prepare_data(df, label_col='main_resolution', test_size=0.2, random_state=None, use_k_best=False, k=10):
    df_filtered = df[(df['is_tcp'] == 0) & (df['is_udp'] == 1)].copy()
    counts = df_filtered[label_col].value_counts()
    valid_classes = counts[counts >= 2].index
    df_filtered = df_filtered[df_filtered[label_col].isin(valid_classes)]

    drop_cols = ['folder', 'main_fmt', 'path', label_col]
    drop_cols = [col for col in drop_cols if col in df_filtered.columns]
    X = df_filtered.drop(columns=drop_cols)

    for col in X.columns:
        if X[col].dtype == 'object':
            X[col] = X[col].astype(str).apply(lambda x: hash(x) % 10**8)

    y = df_filtered[label_col]

    # 过滤常数特征
    constant_features = [col for col in X.columns if X[col].nunique() <= 1]
    if constant_features:
        print(f"[过滤常数特征] 共{len(constant_features)}个特征被剔除: {constant_features}")
        X = X.drop(columns=constant_features)

    feature_names = X.columns.tolist()

    # 特征选择（可选）
    if use_k_best:
        selector = SelectKBest(score_func=f_classif, k=min(k, X.shape[1]))
        X_new = selector.fit_transform(X, y)
        selected_mask = selector.get_support()
        feature_names = X.columns[selected_mask].tolist()
        X = pd.DataFrame(X_new, columns=feature_names)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=None, stratify=y
    )
    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test = scaler.transform(X_test)

    return X_train, X_test, y_train.values, y_test.values, feature_names

# (2) 用固定参数训练大模型
def train_large_model(X_train, y_train):
    best_params = {
        'bootstrap': True,
        'ccp_alpha': 0.0,
        'class_weight': None,
        'criterion': 'gini',
        'max_depth': None,
        'max_features': 'sqrt',
        'max_leaf_nodes': None,
        'max_samples': None,
        'min_impurity_decrease': 0.0,
        'min_samples_leaf': 1,
        'min_samples_split': 5,
        'min_weight_fraction_leaf': 0.0,
        'n_estimators': 50,
        'random_state': 42,
        'verbose': 0,
        'warm_start': False
    }
    model = RandomForestClassifier(**best_params)
    model.fit(X_train, y_train)
    return model

# (3) 小模型训练（逻辑回归）
def train_small_model(X_train, y_train):
    model = LogisticRegression(max_iter=5000, random_state=42)
    model.fit(X_train, y_train)
    return model

# (4) 协同模型测试
def evaluate_ensemble(small_model, X_test, y_test, X_train, y_train, large_model=None):
    small_proba = small_model.predict_proba(X_test)
    small_conf = np.max(small_proba, axis=1)
    small_pred_indices = np.argmax(small_proba, axis=1)

    classes = small_model.classes_
    small_pred = np.array([classes[i] for i in small_pred_indices])

    threshold = 0.95
    confident_mask = small_conf >= threshold

    final_preds = list(small_pred[confident_mask])
    final_truth = list(y_test[confident_mask])

    if not all(confident_mask):
        print(f"\n小模型低置信度样本数: {np.sum(~confident_mask)}，调用大模型...")

        if large_model is None:
            large_model = train_large_model(X_train, y_train)

        large_pred = large_model.predict(X_test[~confident_mask])
        final_preds += list(large_pred)
        final_truth += list(y_test[~confident_mask])
    else:
        print("\n所有测试样本小模型置信度足够，无需调用大模型")

    acc = accuracy_score(final_truth, final_preds)
    print(f"\n[协同模型准确率] {acc:.4f}")
    print("\n[分类报告]")
    print(classification_report(final_truth, final_preds))

# (5) 特征重要性分析
def show_feature_importance(model, feature_names, top_n=20):
    importances = model.feature_importances_
    feature_importance_df = pd.DataFrame({
        'feature': feature_names,
        'importance': importances
    }).sort_values(by='importance', ascending=False)

    top_n = min(top_n, len(feature_names))
    print(f"\n[模型计算出的前{top_n}个重要特征]：")
    print(feature_importance_df.head(top_n))

    plt.figure(figsize=(10, 6))
    sns.barplot(x='importance', y='feature', data=feature_importance_df.head(top_n))
    plt.title(f"Top {top_n} Important Features for Resolution Prediction")
    plt.tight_layout()
    plt.show()

# (6) 主函数
def main():
    df = pd.read_csv('CESHIDataOverview.csv')

    # 启用 SelectKBest，取前10强特征
    X_train, X_test, y_train, y_test, feature_names = prepare_data(df, use_k_best=True, k=10)
    print("\n[单变量方差分析筛选的Top10特征]：")
    print(feature_names)

    # 训练小模型和固定参数大模型
    small_model = train_small_model(X_train, y_train)
    large_model = train_large_model(X_train, y_train)

    # 协同评估
    evaluate_ensemble(small_model, X_test, y_test, X_train, y_train, large_model=large_model)

    # 显示大模型特征重要性
    show_feature_importance(large_model, feature_names)

if __name__ == '__main__':
    main()
