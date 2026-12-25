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

if not os.path.exists(model_path):
    print('Model file not found, retraining...')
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
else:
    print('Loading model:', model_path)

with open(model_path, 'rb') as f:
    rf_model = pickle.load(f)

test_df = pd.read_csv('test_data.csv')
X_test_data = test_df[feature_cols]
preds = rf_model.predict(X_test_data)
pred_probas = rf_model.predict_proba(X_test_data)

print()
print('=' * 60)
print('Test Data Prediction Results')
print('=' * 60)
for i, row in test_df.iterrows():
    uid = row['user_id']
    pred = preds[i]
    confidence = max(pred_probas[i])
    top3 = sorted(zip(rf_model.classes_, pred_probas[i]), key=lambda x: x[1], reverse=True)[:3]
    top3_str = ', '.join([f'{cls}({proba:.1%})' for cls, proba in top3])
    print(f'User {uid}: Predicted = {pred} (Confidence: {confidence:.2%})')
    print(f'  Top3: {top3_str}')

result_df = test_df.copy()
result_df['predicted_label'] = preds
result_df['confidence'] = [max(p) for p in pred_probas]
result_df.to_csv('test_predictions.csv', index=False, encoding='utf-8-sig')
print()
print('Results saved to test_predictions.csv')
