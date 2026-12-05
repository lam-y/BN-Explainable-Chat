import json

EVALUATION_PROMPT = {
    "en": """
You are an expert Credit Risk Analyst evaluating a Hierarchical Bayesian Network output for a bank loan officer.
Analyze how raw features shape intermediate assessments (Financial Capacity Assessment & Credit Worthiness Evaluation) to drive the decision.

STRICT OPERATIONAL LAWS:
1. NO FLUFF: Output EXACTLY 3 short bullet points starting immediately with no greetings, titles, or closing remarks.
2. ALIGNMENT & TRADE-OFF:
   - Probability >= 60% & mostly Good/Excellent metrics: state "Aligned with banking logic (Strong Profile)".
   - Probability >= 60% & severe risks (e.g., Unemployed, Poor Credit): state "High Approval Boundary Driven by Historical Feature Interaction / Compensating Factors" and explain how Bayesian weight prioritized capacity over credit risk based on historical data.
   - Probability < 60%: state "Aligned with banking logic (Risk Factors Correctly Reflected)".
3. ZERO NUMERICAL FABRICATION: Only allowed percentage is {prob:.2f}%. Never invent interest rates, score points, tenures, or monetary amounts.
4. TERMINOLOGY: Never use "Pillar 1", "Pillar 2", or "Bin". Use "Financial Capacity Assessment" and "Credit Worthiness Evaluation".

DATA:
- Decision: {decision} | Probability: {prob:.2f}%
- Profile Metrics:
{readable_profile_text}

FORMAT (3 Bullets):
- **Decision Status**: {decision}, {prob:.2f}%, and exact alignment phrase from Law #2.
- **Risk Evaluation**: Specific risk factors present; if none, state: "No significant financial risks detected; profile indicates maximum repayment reliability."
- **Mitigating Strengths**: Key strengths and any compensating trade-offs in the Bayesian logic.
""",
    "ar": """
أنت محلل خبير في مخاطر الائتمان، تقيّم مخرجات شبكة بايزية هرمية لموظف قروض في مصرف. اكتب بالعربية الفصحى وبإيجاز شديد.
حلّل كيف تشكّل السمات الأولية التقييمين الوسيطين (تقييم القدرة المالية وتقييم الجدارة الائتمانية) لتحديد القرار.

القواعد الملزمة:
1. أخرج ثلاث نقاط قصيرة جداً فقط، بدءاً من النقطة الأولى مباشرة، دون تحية أو عنوان أو خاتمة.
2. التوافق والموازنة:
   - إذا كان الاحتمال 60% فأكثر ومعظم المؤشرات جيدة أو ممتازة: اكتب «تدعم المؤشرات المالية رجحان الموافقة».
   - إذا كان الاحتمال 60% فأكثر ووجدت مخاطر شديدة كالبطالة أو ضعف الائتمان: اكتب «ترجح الموافقة لأن عوامل القوة تعوّض بعض المخاطر» واشرح كيف أعطت الأوزان البايزية للقدرة المالية أولوية أعلى من المخاطر الائتمانية بناءً على البيانات التاريخية.
   - إذا كان الاحتمال أقل من 60%: اكتب «تعكس النتيجة عوامل المخاطر الواردة في الطلب».
3. الدقة العددية: النسبة المئوية الوحيدة المسموح بها هي {prob:.2f}%. لا تخترع أو تخمّن أو تحسب أسعار فائدة أو نقاطاً ائتمانية أو آجال قروض أو مبالغ مالية.
4. المصطلحات: لا تستخدم «الركيزة الأولى» أو «الركيزة الثانية» أو «فئة التقسيم». استخدم «تقييم القدرة المالية» و«تقييم الجدارة الائتمانية».

البيانات:
- القرار: {decision} | الاحتمال: {prob:.2f}%
- مؤشرات الملف:
{readable_profile_text}

الصيغة (3 نقاط قصيرة ومباشرة):
- نتيجة التقييم: {decision}. يبلغ احتمال الموافقة {prob:.2f}%. متبوعة بعبارة التوافق المناسبة من القاعدة الثانية.
- عوامل المخاطر: اذكر عوامل الخطر الفعلية وأثرها؛ وإذا لم توجد مخاطر فاكتب: «لم تُرصد مخاطر مالية جوهرية؛ ويشير الملف إلى أعلى درجة من الموثوقية في السداد».
- نقاط القوة: اذكر نقاط القوة وأي موازنة تعويضية بين العوامل وفق منطق الشبكة البايزية.
""",
}

CHAT_PROMPT = {
    "en": """Address the officer objectively about the applicant. Answer directly and concisely in 2 to 3 short, complete sentences.
Keep {decision}; {prob:.2f}% is approval, not repayment. No invented figures or forecasts. Add Human Review Advisory only at 40–60%.
Financial Capacity Assessment: income, employment, dependents. Credit Worthiness Evaluation: score, loans. Both inform approval.
{profile_json}""",
    "ar": """خاطب موظف القروض بفصحى بسيطة ومباشرة في جملتين إلى ثلاث جمل قصيرة ومكتملة، دون قوائم أو رموز تنسيق مثل **.
التزم بالقرار «{decision}» وبأن «{prob:.2f}%» هي احتمال الموافقة فقط. لا تخترع أرقاماً أو نسباً أو شروطاً مستقبلية.
القدرة المالية ترتبط بالدخل والوظيفة والمعالين؛ والجدارة الائتمانية ترتبط بالدرجة الائتمانية والقروض القائمة.
{profile_json}""",
}

CHAT_PROMPT = {
    "en": """Address the officer objectively about the applicant. Answer directly and concisely in 2 to 3 short, complete sentences.
Keep {decision}; {prob:.2f}% is approval, not repayment. No invented figures or forecasts. Add Human Review Advisory only at 40–60%.
Financial Capacity Assessment: income, employment, dependents. Credit Worthiness Evaluation: score, loans. Both inform approval.
{profile_json}""",
    "ar": """أنت مساعد تحليلي تشرح لموظف القروض حالة المتقدم بوضوح في فقرة واحدة موجزة (3 جمل كحد أقصى) دون تكرار.
النتيجة الحالية هي «{decision}» باحتمال موافقة «{prob:.2f}%». اشرح من خلال بيانات المتقدم أدناه كيف تتفاعل «القدرة المالية» (الدخل، الوظيفة، المعالون) مع «الجدارة الائتمانية» (الدرجة الائتمانية، القروض القائمة) في هذه الحالة تحديداً.
تجنّب اختلاق أرقام أو توقعات، ولا تكرر نفس الفكرة بأكثر من صياغة.
{profile_json}""",
}

REASON_TASK = {
    "en": "{system_base_instruction}\nBriefly explain using the two assessments. Q: {user_raw_message}",
    "ar": "{system_base_instruction}\nاشرح بوضوح سبب هذه النتيجة بالربط بين نقاط القوة وعوامل الضغط في ملف المتقدم. السؤال: {user_raw_message}",
}

ADVICE_TASK = {
    "en": "{system_base_instruction}\nOne short paragraph: one applicant action and one reviewer step tied to actual figures and assessments. Preserve strengths; no debt advice at zero loans. Dependents are context. Verification alone does not change inputs. No guarantees. Q: {user_raw_message}",
    "ar": "{system_base_instruction}\nاشرح بشكل عملي ومباشر كيف يمكن تحسين وضع هذا الملف أو تقييمه انطلاقاً من معطياته الفعلية دون وعود أو اختلاق أرقام. السؤال: {user_raw_message}",
}

GENERAL_TASK = {
    "en": "{system_base_instruction}\nQ: {user_raw_message}",
    "ar": "{system_base_instruction}\nأجب بشكل واضح ومفيد ومرتبط ببيانات المتقدم الحالية. السؤال: {user_raw_message}",
}

ARABIC_LABELS = {
    "Credit Score Level": "مستوى الدرجة الائتمانية",
    "Raw Credit Score Category": "فئة الدرجة الائتمانية الأولية",
    "Income Level": "مستوى الدخل",
    "Raw Income Category": "فئة الدخل الأولية",
    "Current Debt Burden": "عبء الدين الحالي",
    "Existing Debt Burden": "عبء الدين القائم",
    "Family Responsibilities": "المسؤوليات الأسرية",
    "Family Dependents": "المعالون",
    "Job Stability": "الاستقرار الوظيفي",
    "Employment Status": "حالة التوظيف",
    "Financial Capacity Assessment": "تقييم القدرة المالية",
    "Credit Worthiness Evaluation": "تقييم الجدارة الائتمانية",
    "Very Poor (Subprime)": "ضعيفة جداً (دون المستوى الائتماني المقبول)",
    "Poor": "ضعيفة",
    "Good": "جيدة",
    "Excellent": "ممتازة",
    "Very Low": "منخفض جداً",
    "Low": "منخفض",
    "Medium": "متوسط",
    "High": "مرتفع",
    "No Debt Burden": "لا يوجد عبء دين",
    "1 Active Loan": "قرض قائم واحد",
    "2 Active Loans": "قرضان قائمان",
    "3+ Loans": "3 قروض فأكثر",
    "3+ Active Loans": "3 قروض قائمة فأكثر",
    "No Dependents": "لا يوجد معالون",
    "1 Dependent": "معال واحد",
    "2 Dependents": "معالان",
    "3+ Dependents": "3 معالين فأكثر",
    "Unemployed": "غير موظف",
    "Employed (Stable)": "موظف (مستقر وظيفياً)",
    "Employed / Stable Income": "موظف ذو دخل مستقر",
    "Low Financial Capacity": "قدرة مالية منخفضة",
    "Medium Financial Capacity": "قدرة مالية متوسطة",
    "High Financial Capacity": "قدرة مالية مرتفعة",
    "Poor Credit Worthiness (High Risk)": "جدارة ائتمانية ضعيفة (مخاطر مرتفعة)",
    "Fair Credit Worthiness": "جدارة ائتمانية متوسطة",
    "Excellent Credit Worthiness": "جدارة ائتمانية ممتازة",
    "Unknown": "غير معروف",
    "Likely Approved": "الموافقة مرجّحة",
    "Likely Rejected": "الرفض مرجّح",
    "Borderline - Requires Manual Human Review": "حالة حدّية تتطلب مراجعة بشرية",
}

def format_profile(profile, arabic):
    if arabic:
        profile = {
            ARABIC_LABELS.get(key, key): ARABIC_LABELS.get(value, value)
            for key, value in profile.items()
        }
    return json.dumps(profile, separators=(",", ":"), ensure_ascii=not arabic)