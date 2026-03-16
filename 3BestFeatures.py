import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_val_score
from sklearn.preprocessing import StandardScaler

def load_and_preprocess(csv_path, label_col='main_resolution'):
    df = pd.read_csv(csv_path)

    # 过滤条件和标签
    df_filtered = df[(df['is_tcp'] == 0) & (df['is_udp'] == 1)].copy()
    counts = df_filtered[label_col].value_counts()
    valid_classes = counts[counts >= 2].index
    df_filtered = df_filtered[df_filtered[label_col].isin(valid_classes)]

    drop_cols = ['folder', 'main_fmt', 'path', label_col]
    drop_cols = [col for col in drop_cols if col in df_filtered.columns]

    X = df_filtered.drop(columns=drop_cols)

    # 把非数值列转换成hash数值（防止模型报错）
    for col in X.columns:
        if X[col].dtype == 'object':
            X[col] = X[col].astype(str).apply(lambda x: hash(x) % 10**8)

    y = df_filtered[label_col]

    # 去除常数特征
    constant_feats = [col for col in X.columns if X[col].nunique() <= 1]
    if constant_feats:
        print(f"剔除常数特征: {constant_feats}")
        X = X.drop(columns=constant_feats)

    return X, y

def find_best_feature_subset(X, y):
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    rf = RandomForestClassifier(n_estimators=100, random_state=42)

    # 训练一次计算特征重要性
    rf.fit(X_scaled, y)
    importances = rf.feature_importances_

    feature_importance_df = pd.DataFrame({
        'feature': X.columns,
        'importance': importances
    }).sort_values(by='importance', ascending=False).reset_index(drop=True)

    print("特征重要性排序：")
    print(feature_importance_df)

    best_score = 0
    best_features = None

    print("\n开始递增特征子集交叉验证：")
    for k in range(1, len(feature_importance_df) + 1):
        selected_feats = feature_importance_df['feature'].iloc[:k].values
        X_sub = X[selected_feats]
        X_sub_scaled = scaler.fit_transform(X_sub)

        scores = cross_val_score(
            RandomForestClassifier(n_estimators=100, random_state=42),
            X_sub_scaled, y, cv=5, scoring='accuracy'
        )
        mean_score = scores.mean()
        print(f"前{k}个特征，CV准确率: {mean_score:.4f}")

        if mean_score > best_score:
            best_score = mean_score
            best_features = selected_feats

    print("\n最优特征组合:")
    for i, f in enumerate(best_features, 1):
        print(f"{i}. {f}")
    print(f"最高5折CV准确率: {best_score:.4f}")

    return best_features, best_score

def main():
    X, y = load_and_preprocess('CESHIDataOverview.csv')
    best_features, best_score = find_best_feature_subset(X, y)

    # 保存结果
    pd.DataFrame(best_features, columns=['feature']).to_csv('best_features_rf.csv', index=False)
    print("\n最优特征列表已保存到 best_features_rf.csv")

if __name__ == '__main__':
    main()
