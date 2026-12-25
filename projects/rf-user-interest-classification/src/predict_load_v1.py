import pandas as pd
import pickle
import os
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

feature_cols = [
    'age', 'gender', 'city_level', 'device_type',
    'read_beauty', 'read_tech', 'read_game', 'read_food', 'read_sport',
    'total_read_time', 'active_days',
    'like_rate', 'comment_rate', 'share_rate',
    'night_active'
]

model_path = 'rf_model.pkl'

def train_and_save_model():
    print('Training model...')
    df = pd.read_csv('user_behavior_data.csv')
    X = df[feature_cols]
    y = df['interest_label']
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    rf_model = RandomForestClassifier(
        n_estimators=100,
        max_depth=15,
        min_samples_split=5,
        min_samples_leaf=2,
        max_features='sqrt',
        bootstrap=True,
        oob_score=True,
        n_jobs=-1,
        random_state=42,
        class_weight='balanced'
    )
    rf_model.fit(X_train, y_train)
    with open(model_path, 'wb') as f:
        pickle.dump(rf_model, f)
    print('Model saved to', model_path)
    return rf_model

if not os.path.exists(model_path):
    rf_model = train_and_save_model()
else:
    try:
        with open(model_path, 'rb') as f:
            rf_model = pickle.load(f)
    except Exception as e:
        print(f'Failed to load model: {e}')
        rf_model = train_and_save_model()

test_df = pd.read_csv('test_data.csv')
X_test = test_df[feature_cols]

preds = rf_model.predict(X_test)
probas = rf_model.predict_proba(X_test)

print('=' * 60)
print('V1 - Direct Load Model Prediction')
print('=' * 60)
for i, uid in enumerate(test_df['user_id']):
    print(f'{uid} -> {preds[i]} (confidence: {max(probas[i]):.4f})')
