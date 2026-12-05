export type Language = "en" | "ar";

const arabic: Record<string, string> = {
  "Loan Decision Support System": "نظام دعم قرار القروض",
  "Enter your data to evaluate loan approval": "أدخل البيانات لتقييم طلب القرض",
  "Credit Score (300–850)": "الدرجة الائتمانية (\u2066300–850\u2069)",
  "Annual Income": "الدخل السنوي",
  "Existing Loans": "عدد القروض القائمة",
  "Number of Dependents": "عدد المعالين",
  "Employment Status": "هل المتقدم موظف؟",
  "Yes": "نعم",
  "No": "لا",
  "Required": "حقل مطلوب",
  "Processing...": "جارٍ التقييم...",
  "Evaluate": "تقييم الطلب",
  "Running Bayesian Network & AI Interpretation...": "جارٍ حساب النتيجة وإعداد التفسير...",
  "Analyzing risk constraints...": "جارٍ تحليل عوامل المخاطر...",
  "System is thinking...": "جارٍ إعداد الرد...",
  "Type your follow-up risk inquiry here...": "اكتب سؤالك حول نتيجة التقييم...",
  "Send": "إرسال",
  "Server error or UI binding issue.": "تعذّر الحصول على رد من الخادم.",
  "Server connection error. Please check if backend is running.": "تعذّر الاتصال بالخادم. تحقق من تشغيل الخدمة.",
  "Likely Approved": "الموافقة مرجّحة",
  "Likely Rejected": "الرفض مرجّح",
  "Borderline - Requires Manual Human Review": "حالة حدّية تتطلب مراجعة بشرية",
  "Input Validation Error": "خطأ في بيانات الإدخال",
  "Invalid input values detected.": "تحقق من القيم المدخلة.",
  "Explanation": "التفسير"
};

export function translate(language: Language, text: string) {
  return language === "ar" ? arabic[text] ?? text : text;
}
