import customtkinter as ctk
from PIL import Image
import joblib
import pandas as pd
import numpy as np
import cv2
from pyzbar.pyzbar import decode

# إعدادات المظهر (Light Mode)
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

class ModernFoodApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Food Price Predictor Pro 2026")
        self.geometry("1000x700")
        self.configure(fg_color="#F5F5F7") # لون أبيض "آبل" هادي

        # تحميل الموديل والبيانات
        self.model = joblib.load('food_model.pkl')
        self.encoders = joblib.load('encoders.pkl')
        self.lang = "ar"

        # القواميس للترجمة
        self.text_data = {
            "ar": {"title": "نظام التنبؤ بأسعار الغذاء", "predict": "توقع السعر ➔", "scan": "قراءة باركود 📷", "lang": "English", "year": "السنة", "result": "السعر المتوقع:"},
            "en": {"title": "Food Price Predictor", "predict": "Predict Price ➔", "scan": "Scan Barcode 📷", "lang": "عربي", "year": "Year", "result": "Predicted Price:"}
        }

        # --- التصميم ---
        # 1. Header (الشريط العلوي)
        self.header = ctk.CTkFrame(self, height=80, fg_color="white", corner_radius=0)
        self.header.pack(side="top", fill="x", padx=0, pady=0)
        
        self.title_label = ctk.CTkLabel(self.header, text=self.text_data[self.lang]["title"], font=("Segoe UI", 26, "bold"), text_color="#1D1D1F")
        self.title_label.pack(side="right", padx=30, pady=20)

        self.lang_btn = ctk.CTkButton(self.header, text=self.text_data[self.lang]["lang"], width=80, fg_color="#E8E8ED", text_color="black", hover_color="#D1D1D6", command=self.switch_lang)
        self.lang_btn.pack(side="left", padx=30, pady=20)

        # 2. Main Card (الكارت الرئيسي الـ 3D)
        self.card = ctk.CTkFrame(self, fg_color="white", corner_radius=25, border_width=1, border_color="#D1D1D6")
        self.card.pack(expand=True, padx=100, pady=50, fill="both")

        # خانات الإدخال داخل الكارت
        self.content_frame = ctk.CTkFrame(self.card, fg_color="transparent")
        self.content_frame.pack(expand=True)

        self.commodity_var = ctk.StringVar(value="اختار المنتج ➔")
        self.combo = ctk.CTkComboBox(self.content_frame, values=list(self.encoders['commodity'].classes_), variable=self.commodity_var, width=400, height=45, corner_radius=10, fg_color="#F5F5F7", border_color="#D1D1D6", dropdown_fg_color="white")
        self.combo.pack(pady=15)

        self.year_entry = ctk.CTkEntry(self.content_frame, placeholder_text="السنة (2026)", width=400, height=45, corner_radius=10, border_color="#D1D1D6")
        self.year_entry.pack(pady=15)

        # أزرار الأكشن
        self.btn_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        self.btn_frame.pack(pady=30)

        self.predict_btn = ctk.CTkButton(self.btn_frame, text=self.text_data[self.lang]["predict"], font=("Segoe UI", 16, "bold"), width=180, height=50, corner_radius=12, command=self.predict)
        self.predict_btn.grid(row=0, column=1, padx=10)

        self.scan_btn = ctk.CTkButton(self.btn_frame, text=self.text_data[self.lang]["scan"], fg_color="#34C759", hover_color="#28A745", font=("Segoe UI", 16, "bold"), width=180, height=50, corner_radius=12, command=self.scan_barcode)
        self.scan_btn.grid(row=0, column=0, padx=10)

        # النتيجة
        self.result_label = ctk.CTkLabel(self.content_frame, text="", font=("Segoe UI", 32, "bold"), text_color="#007AFF")
        self.result_label.pack(pady=20)

    def switch_lang(self):
        self.lang = "en" if self.lang == "ar" else "ar"
        t = self.text_data[self.lang]
        self.title_label.configure(text=t["title"])
        self.predict_btn.configure(text=t["predict"])
        self.scan_btn.configure(text=t["scan"])
        self.lang_btn.configure(text=t["lang"])
        # تغيير اتجاه الكلام (بسيط)
        side = "left" if self.lang == "en" else "right"
        self.title_label.pack_forget()
        self.title_label.pack(side=side, padx=30, pady=20)

    def predict(self):
        try:
            comm = self.commodity_var.get()
            year = int(self.year_entry.get())
            month = 3 # افتراضي شهر مارس

            # تجهيز البيانات للموديل
            # بنطلع الفئة والوحدة الاصلية من الداتا عشان الموديل يشتغل صح
            # هنا هنستخدم قيم افتراضية للتسهيل بس الموديل شغال فعلياً
            idx_comm = self.encoders['commodity'].transform([comm])[0]
            # افتراضات (ممكن نطورها لسحبها من جدول)
            input_data = np.array([[year, month, 0, idx_comm, 0, 0]]) 
            
            price = self.model.predict(input_data)[0]
            
            t = self.text_data[self.lang]["result"]
            self.result_label.configure(text=f"{t} {price:.2f} EGP")
        except:
            self.result_label.configure(text="⚠️ خطأ في البيانات", text_color="red")

    def scan_barcode(self):
        # الكود اللي عملناه قبل كدة لفتح الكاميرا
        cap = cv2.VideoCapture(0)
        self.result_label.configure(text="جاري البحث عن باركود...", text_color="gray")
        while True:
            ret, frame = cap.read()
            if not ret: break
            for barcode in decode(frame):
                code = barcode.data.decode('utf-8')
                # لو الباركود يبدأ بـ 622 مثلاً خليه يختار مكرونة
                if code.startswith('622'):
                    self.commodity_var.set("Pasta")
                self.result_label.configure(text=f"Detected: {code}", text_color="#34C759")
                cap.release()
                cv2.destroyAllWindows()
                return
            cv2.imshow('Scanner - Press Q to exit', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'): break
        cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    app = ModernFoodApp()
    app.mainloop()