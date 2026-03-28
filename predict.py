import joblib
import pandas as pd

# تحميل الموديل والتحويلات
try:
    model = joblib.load('food_model.pkl')
    encoders = joblib.load('encoders.pkl')
except:
    print("❌ خطأ: لازم تشغلي train.py الأول!")
    exit()

def get_prediction():
    print("\n--- مرحباً بك في نظام التنبؤ الذكي بأسعار الغذاء ---")
    try:
        year = int(input("📅 دخل السنة (مثلاً 2025): "))
        month = int(input("📅 دخل الشهر (1-12): "))
        
        # عرض الفئات
        categories = list(encoders['category'].classes_)
        print("\nفئات السلع المتاحة: ", ", ".join(categories))
        category_input = input("⬅️ اختار الفئة: ").strip()
        
        # محاولة مطابقة الفئة حتى لو الحروف صغيرة/كبيرة
        category = next((c for c in categories if c.lower() == category_input.lower()), category_input)

        # عرض السلع
        commodities = list(encoders['commodity'].classes_)
        print("\nبعض السلع المتاحة: ", ", ".join(commodities[:10]))
        commodity_input = input("⬅️ اكتب اسم السلعة: ").strip()
        commodity = next((c for c in commodities if c.lower() == commodity_input.lower()), commodity_input)

        # عرض الوحدات
        units = list(encoders['unit'].classes_)
        print("\nالوحدات المتاحة: ", ", ".join(units))
        unit_input = input("⬅️ الوحدة: ").strip()
        unit = next((u for u in units if u.lower() == unit_input.lower()), unit_input)

        market = "National Average"

        # التنبؤ
        input_df = pd.DataFrame([{
            'year': year,
            'month': month,
            'category': encoders['category'].transform([category])[0],
            'commodity': encoders['commodity'].transform([commodity])[0],
            'unit': encoders['unit'].transform([unit])[0],
            'market': encoders['market'].transform([market])[0]
        }])

        prediction = model.predict(input_df)[0]
        
        print("-" * 35)
        print(f"💰 السعر المتوقع لـ ({commodity}) هو: {prediction:.2f} جنيه")
        print("-" * 35)

    except Exception as e:
        print(f"\n❌ حصل غلط! اتأكدي من كتابة الاسم صح.")
        print(f"نصيحة: الموديل بيعرف: Pasta, Rice, Meat (beef), Oil (vegetable)")

if __name__ == "__main__":
    get_prediction()