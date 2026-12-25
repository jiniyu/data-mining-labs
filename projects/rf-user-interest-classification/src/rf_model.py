# -*- coding: utf-8 -*-
"""
Random Forest User Interest Classification Case
Enterprise: Content Platform (Articles, Videos, Live)
Goal: Auto-label user interests (Beauty, Tech, Game, Food, Sports)
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

# 设置中文字体，解决图表中文显示问题
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

# 设置随机种子，确保结果可复现
np.random.seed(42)

# ========================================
# Step 1: Generate Simulated Data（生成模拟数据）
# ========================================

def generate_user_data(n_samples=10000):
    """
    生成用户行为数据
    Features特征: 用户画像、内容消费、互动行为、时间特征
    """
    data = []
    
    # 兴趣标签类别
    interests = ['Beauty', 'Tech', 'Game', 'Food', 'Sports']
    
    for i in range(n_samples):
        # 随机选择主要兴趣
        primary_interest = np.random.choice(interests)
        
        # 根据不同兴趣生成对应特征数据
        if primary_interest == 'Beauty':
            age = np.random.normal(25, 5)  # 年龄均值25，标准差5
            gender = np.random.choice([0, 1], p=[0.1, 0.9])  # 90%女性
            read_beauty = np.random.randint(50, 200)  # 美妆阅读数
            read_tech = np.random.randint(0, 20)
            read_game = np.random.randint(0, 30)
            read_food = np.random.randint(20, 80)
            read_sport = np.random.randint(5, 40)
            like_rate = np.random.uniform(0.15, 0.35)  # 点赞率
            comment_rate = np.random.uniform(0.05, 0.15)  # 评论率
            share_rate = np.random.uniform(0.08, 0.20)  # 分享率
            night_active = np.random.choice([0, 1], p=[0.3, 0.7])  # 夜间活跃度
            
        elif primary_interest == 'Tech':
            age = np.random.normal(30, 8)
            gender = np.random.choice([0, 1], p=[0.7, 0.3])  # 70%男性
            read_beauty = np.random.randint(0, 15)
            read_tech = np.random.randint(80, 250)
            read_game = np.random.randint(30, 100)
            read_food = np.random.randint(10, 50)
            read_sport = np.random.randint(20, 60)
            like_rate = np.random.uniform(0.08, 0.20)
            comment_rate = np.random.uniform(0.10, 0.25)
            share_rate = np.random.uniform(0.12, 0.28)
            night_active = np.random.choice([0, 1], p=[0.5, 0.5])
            
        elif primary_interest == 'Game':
            age = np.random.normal(22, 6)
            gender = np.random.choice([0, 1], p=[0.6, 0.4])
            read_beauty = np.random.randint(0, 20)
            read_tech = np.random.randint(40, 120)
            read_game = np.random.randint(100, 300)
            read_food = np.random.randint(30, 90)
            read_sport = np.random.randint(10, 50)
            like_rate = np.random.uniform(0.12, 0.28)
            comment_rate = np.random.uniform(0.15, 0.30)
            share_rate = np.random.uniform(0.10, 0.22)
            night_active = np.random.choice([0, 1], p=[0.2, 0.8])
            
        elif primary_interest == 'Food':
            age = np.random.normal(28, 10)
            gender = np.random.choice([0, 1], p=[0.4, 0.6])
            read_beauty = np.random.randint(30, 100)
            read_tech = np.random.randint(5, 30)
            read_game = np.random.randint(0, 25)
            read_food = np.random.randint(60, 200)
            read_sport = np.random.randint(15, 50)
            like_rate = np.random.uniform(0.18, 0.38)
            comment_rate = np.random.uniform(0.08, 0.18)
            share_rate = np.random.uniform(0.15, 0.30)
            night_active = np.random.choice([0, 1], p=[0.4, 0.6])
            
        else:  # Sports
            age = np.random.normal(32, 9)
            gender = np.random.choice([0, 1], p=[0.8, 0.2])  # 80%男性
            read_beauty = np.random.randint(0, 10)
            read_tech = np.random.randint(20, 60)
            read_game = np.random.randint(30, 80)
            read_food = np.random.randint(40, 100)
            read_sport = np.random.randint(80, 250)
            like_rate = np.random.uniform(0.10, 0.25)
            comment_rate = np.random.uniform(0.12, 0.22)
            share_rate = np.random.uniform(0.08, 0.18)
            night_active = np.random.choice([0, 1], p=[0.6, 0.4])
        
        # 计算总阅读时长（分钟）
        total_read_time = (
            read_beauty * 3 + read_tech * 5 + read_game * 4 + 
            read_food * 3 + read_sport * 4
        ) + np.random.normal(0, 50)
        total_read_time = max(0, total_read_time)
        
        # 活跃天数
        active_days = np.random.randint(15, 31)
        
        # 设备类型: 0=手机, 1=平板, 2=PC
        device_type = np.random.choice([0, 1, 2], p=[0.5, 0.4, 0.1])
        
        # 城市级别: 0=一线, 1=二线, 2=三线, 3=其他
        city_level = np.random.choice([0, 1, 2, 3], p=[0.3, 0.35, 0.25, 0.1])
        
        # 添加噪声，使数据更真实
        read_beauty = max(0, int(read_beauty + np.random.normal(0, 10)))
        read_tech = max(0, int(read_tech + np.random.normal(0, 10)))
        read_game = max(0, int(read_game + np.random.normal(0, 10)))
        read_food = max(0, int(read_food + np.random.normal(0, 10)))
        read_sport = max(0, int(read_sport + np.random.normal(0, 10)))
        
        data.append({
            'user_id': f'U{i+1:05d}',
            'age': max(16, min(60, int(age))),
            'gender': gender,  # 0=男, 1=女
            'city_level': city_level,
            'device_type': device_type,
            'read_beauty': read_beauty,
            'read_tech': read_tech,
            'read_game': read_game,
            'read_food': read_food,
            'read_sport': read_sport,
            'total_read_time': int(total_read_time),
            'active_days': active_days,
            'like_rate': round(like_rate, 3),
            'comment_rate': round(comment_rate, 3),
            'share_rate': round(share_rate, 3),
            'night_active': night_active,
            'interest_label': primary_interest
        })
    
    return pd.DataFrame(data)


# ========================================
# Step 2: Generate and Save Data（生成并保存数据）
# ========================================

print("=" * 60)
print("Random Forest User Interest Classification")
print("=" * 60)

print("\n[1] Generating simulated data...")
df = generate_user_data(n_samples=10000)
print(f"[OK] Generated {len(df)} user records")
print(f"[OK] Number of features: {len(df.columns) - 2}")
print(f"[OK] Interest label distribution:")
print(df['interest_label'].value_counts())

# 保存原始数据
df.to_csv('user_behavior_data.csv', index=False, encoding='utf-8-sig')
print("\n[OK] Data saved to user_behavior_data.csv")


# ========================================
# Step 3: Data Preprocessing（数据预处理）
# ========================================

print("\n[2] Data preprocessing...")

# 特征列
feature_cols = [
    'age', 'gender', 'city_level', 'device_type',
    'read_beauty', 'read_tech', 'read_game', 'read_food', 'read_sport',
    'total_read_time', 'active_days', 
    'like_rate', 'comment_rate', 'share_rate',
    'night_active'
]

X = df[feature_cols]  # 特征矩阵
y = df['interest_label']  # 目标标签

# 划分训练集和测试集
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print(f"[OK] Training set: {len(X_train)} records")
print(f"[OK] Test set: {len(X_test)} records")


# ========================================
# Step 4: Train Random Forest Model（训练随机森林模型）
# ========================================

print("\n[3] Training Random Forest model...")

rf_model = RandomForestClassifier(
    n_estimators=100,        # 100棵树
    max_depth=15,            # 最大深度15
    min_samples_split=5,     # 节点分裂最小样本数
    min_samples_leaf=2,      # 叶子节点最小样本数
    max_features='sqrt',     # 每个节点考虑的特征数（sqrt(15)≈4）
    bootstrap=True,          # 使用Bootstrap采样
    oob_score=True,          # 计算OOB（袋外）得分
    n_jobs=-1,               # 使用所有CPU核心
    random_state=42,
    class_weight='balanced'  # 处理类别不平衡
)

rf_model.fit(X_train, y_train)

print("[OK] Model training completed")
print(f"[OK] OOB Score: {rf_model.oob_score_:.4f}")


# ========================================
# Step 5: Model Evaluation（模型评估）
# ========================================

print("\n[4] Model evaluation...")

# 预测
y_pred = rf_model.predict(X_test)
y_pred_proba = rf_model.predict_proba(X_test)

# 计算准确率
accuracy = accuracy_score(y_test, y_pred)
print(f"\nTest Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")

# 分类报告
print("\nClassification Report:")
report_dict = classification_report(y_test, y_pred, 
    target_names=['Beauty', 'Tech', 'Game', 'Food', 'Sports'], 
    output_dict=True)
print(classification_report(y_test, y_pred, 
    target_names=['Beauty', 'Tech', 'Game', 'Food', 'Sports']))


# ========================================
# Step 6: Feature Importance Analysis（特征重要性分析）
# ========================================

print("\n[5] Feature importance analysis...")

feature_importance = pd.DataFrame({
    'feature': feature_cols,
    'importance': rf_model.feature_importances_
}).sort_values('importance', ascending=False)

print("\nTop 10 Important Features:")
print(feature_importance.head(10).to_string(index=False))

# 保存特征重要性
feature_importance.to_csv('feature_importance.csv', index=False)
print("\n[OK] Feature importance saved to feature_importance.csv")


# ========================================
# Step 7: Visualization（可视化）
# ========================================

print("\n[6] Generating visualization charts...")

# 1. 特征重要性图
plt.figure(figsize=(10, 6))
sns.barplot(data=feature_importance.head(10), x='importance', y='feature', palette='viridis')
plt.title('Random Forest - Top 10 Feature Importance', fontsize=14)
plt.xlabel('Importance Score')
plt.ylabel('Feature')
plt.tight_layout()
plt.savefig('feature_importance.png', dpi=150, bbox_inches='tight')
print("[OK] Feature importance plot: feature_importance.png")

# 2. 混淆矩阵
plt.figure(figsize=(8, 6))
cm = confusion_matrix(y_test, y_pred, labels=['Beauty', 'Tech', 'Game', 'Food', 'Sports'])
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
            xticklabels=['Beauty', 'Tech', 'Game', 'Food', 'Sports'],
            yticklabels=['Beauty', 'Tech', 'Game', 'Food', 'Sports'])
plt.title('Confusion Matrix', fontsize=14)
plt.xlabel('Predicted Label')
plt.ylabel('True Label')
plt.tight_layout()
plt.savefig('confusion_matrix.png', dpi=150, bbox_inches='tight')
print("[OK] Confusion matrix plot: confusion_matrix.png")

# 3. 标签分布图
fig, axes = plt.subplots(1, 2, figsize=(12, 4))
df['interest_label'].value_counts().plot(kind='bar', ax=axes[0], color='skyblue')
axes[0].set_title('Interest Label Distribution (All Data)')
axes[0].set_xlabel('Interest Label')
axes[0].set_ylabel('User Count')
axes[0].tick_params(axis='x', rotation=45)

pd.Series(y_pred).value_counts().plot(kind='bar', ax=axes[1], color='lightgreen')
axes[1].set_title('Predicted Label Distribution (Test Set)')
axes[1].set_xlabel('Interest Label')
axes[1].set_ylabel('User Count')
axes[1].tick_params(axis='x', rotation=45)

plt.tight_layout()
plt.savefig('label_distribution.png', dpi=150, bbox_inches='tight')
print("[OK] Label distribution plot: label_distribution.png")

plt.close('all')


# ========================================
# Step 8: Single User Prediction Examples（单用户预测示例）
# ========================================

print("\n[7] Single user prediction examples...")

sample_users = X_test.iloc[:5]
sample_true = y_test.iloc[:5]
sample_pred = rf_model.predict(sample_users)
sample_proba = rf_model.predict_proba(sample_users)

prediction_examples = []
print("\nUser Interest Prediction Examples:")
print("-" * 80)
for i in range(5):
    user_idx = sample_users.index[i]
    proba_dict = dict(zip(rf_model.classes_, sample_proba[i]))
    top3 = sorted(proba_dict.items(), key=lambda x: x[1], reverse=True)[:3]
    
    example = {
        'user_id': df.loc[user_idx, 'user_id'],
        'true_label': sample_true.iloc[i],
        'pred_label': sample_pred[i],
        'confidence': f"{max(sample_proba[i]):.2%}",
        'top3': top3
    }
    prediction_examples.append(example)
    
    print(f"\nUser {df.loc[user_idx, 'user_id']}:")
    print(f"  True label: {sample_true.iloc[i]}")
    print(f"  Predicted label: {sample_pred[i]} (confidence: {max(sample_proba[i]):.2%})")
    print(f"  Top 3 probabilities: {', '.join([f'{k}({v:.1%})' for k, v in top3])}")


# ========================================
# Step 9: Cross Validation（交叉验证）
# ========================================

print("\n[8] 5-fold Cross Validation...")
cv_scores = cross_val_score(rf_model, X, y, cv=5, scoring='accuracy', n_jobs=-1)
print(f"CV Accuracy: {cv_scores.mean():.4f} (+/- {cv_scores.std()*2:.4f})")