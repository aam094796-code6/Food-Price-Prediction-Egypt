import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score
import joblib
import glob

# 1. البحث عن ملف الداتا
csv_files = glob.glob("*.csv")
df = pd.read_csv(csv_files[0])

# 2. المعالجة
df['date'] = pd.to_datetime(df['date'])
df['year'] = df['date'].dt.year
df['month'] = df['date'].dt.month

encoders = {}
for col in ['category', 'commodity', 'unit', 'market']:
    le = LabelEncoder()
    df[col] = le.fit_transform(df[col].astype(str))
    encoders[col] = le

X = df[['year', 'month', 'category', 'commodity', 'unit', 'market']]
y = df['price']

# 3. تقسيم الداتا لاختبار الدقة
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 4. التدريب
model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# 5. حساب الدقة (الأكيورسي)
y_pred = model.predict(X_test)
accuracy = r2_score(y_test, y_pred) * 100

print(f"\n✅ Accuracy (R-squared): {accuracy:.2f}%")
print("---" * 10)

# حفظ الموديل النهائي بكل الداتا
model.fit(X, y)
joblib.dump(model, 'food_model.pkl')
joblib.dump(encoders, 'encoders.pkl')
print("🚀 تم حفظ الموديل بنجاح!")