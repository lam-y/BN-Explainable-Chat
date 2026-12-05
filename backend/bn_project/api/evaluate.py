from fastapi import APIRouter, Header
import pandas as pd
from pgmpy.inference import VariableElimination
from pydantic import BaseModel, Field
from .prompt_text import ARABIC_LABELS

router = APIRouter()

class LoanInput(BaseModel):
    creditScore: int = Field(..., ge=300, le=850)
    income: int = Field(..., ge=0)
    existingLoans: int = Field(..., ge=0)
    dependents: int = Field(..., ge=0)
    employment: int = Field(..., ge=0, le=1)


def evaluation_factors(data, credit_band, income_band, language):
    risks, strengths = [], []
    if credit_band <= 1:
        risks.append(("The credit score is low.", "الدرجة الائتمانية منخفضة."))
    else:
        strengths.append(
            ("The credit score is favorable.", "الدرجة الائتمانية من نقاط قوة الطلب.")
        )

    if data.existingLoans:
        risks.append((
            f"Number of outstanding loans: {data.existingLoans}.",
            f"عدد القروض القائمة على مقدم الطلب: {data.existingLoans}.",
        ))
    else:
        strengths.append((
            "The applicant has no outstanding loans.",
            "لا توجد قروض قائمة على مقدم الطلب.",
        ))

    if data.employment:
        strengths.insert(0, (
            "Employment supports the applicant's financial capacity.",
            "يدعم وجود وظيفة القدرة المالية لمقدم الطلب.",
        ))
    else:
        risks.append(("The applicant is unemployed.", "مقدم الطلب غير موظف."))

    if income_band <= 1:
        risks.append((
            "Low income limits financial capacity.",
            "يحدّ الدخل المنخفض من القدرة المالية.",
        ))
    elif income_band == 3:
        strengths.append((
            "High income supports financial capacity.",
            "يدعم الدخل المرتفع القدرة المالية.",
        ))

    if data.dependents >= 2:
        risks.append((
            f"Number of dependents supported by the applicant: {data.dependents}.",
            f"عدد المعالين الذين يتحمل مقدم الطلب مسؤوليتهم: {data.dependents}.",
        ))

    def wording_options(factors, empty):
        column = 1 if language == "ar" else 0
        sentences = [factor[column] for factor in factors[:2]]
        return " ".join(sentences) or empty[column]


    return {
        "risk": wording_options(
            risks,
            (
                "No prominent risk factor was identified.",
                "لم تُظهر المؤشرات المدخلة عامل خطر بارزاً.",
            ),
        ),
        "strength": wording_options(
            strengths,
            (
                "No prominent strength was identified.",
                "لم تُظهر المؤشرات المدخلة عامل قوة بارزاً.",
            ),
        ),
    }


def get_approval_probability(network_model, evidence_dict):
    string_evidence = {k: str(v) for k, v in evidence_dict.items()}
    infer = VariableElimination(network_model)
    query_result = infer.query(variables=["Loan"], evidence=string_evidence)
    return float(query_result.values[1]) * 100


def create_evaluate_router(builder, ask_llm, set_last_evaluation):
    network_model = builder.model
    bins = builder.bins

    @router.post("/evaluate")
    def evaluate_loan(data: LoanInput, accept_language: str = Header(default="en")):
        arabic = accept_language.lower().startswith("ar")
        print("[FastAPI] Received an evaluation request.")

        if data.existingLoans > 10 or data.dependents > 10:
            unreal_value = max(data.existingLoans, data.dependents)
            error_msg = (
                f"القيمة المدخلة ({unreal_value}) تتجاوز الحد الأقصى المسموح به وهو 10."
                if arabic
                else f"The inputted value ({unreal_value}) is unrealistically high. Max allowed limit is 10."
            )
            return {
                "decision": "Input Validation Error",
                "probability": 0.0,
                "llm_explanation": error_msg,
            }

        # 1. التقطيع الرقمي (Binning)
        try:
            cs_series = pd.cut(
                [data.creditScore], bins=bins["credit_score"], labels=False, include_lowest=True
            )
            cs_bin = int(cs_series[0])
        except Exception:
            cs_bin = 0

        try:
            inc_series = pd.cut(
                [data.income], bins=bins["annual_income"], labels=False, include_lowest=True
            )
            inc_bin = int(inc_series[0])
        except Exception:
            inc_bin = 0

        el_bin = min(int(data.existingLoans), 3)
        dep_bin = min(int(data.dependents), 3)
        emp_bin = 1 if data.employment >= 1 else 0

        # 2. حساب الركائز الوسيطة
        fin_score = inc_bin + emp_bin - int(dep_bin >= 2)
        financial_capacity = 0 if fin_score <= 0 else (1 if fin_score <= 2 else 2)

        cred_score = cs_bin - el_bin
        credit_worthiness = 0 if cred_score <= 0 else (1 if cred_score <= 1 else 2)

        inputs_dict = {
            "credit_score": cs_bin,
            "annual_income": inc_bin,
            "existing_loans_count": el_bin,
            "num_dependents": dep_bin,
            "employment_status": emp_bin,
            "financial_capacity": financial_capacity,
            "credit_worthiness": credit_worthiness,
        }

        # 3. حساب الاحتمالية وصياغة القرار
        prob = get_approval_probability(network_model, inputs_dict)

        if prob >= 60:
            decision = "Likely Approved"
        elif prob <= 40:
            decision = "Likely Rejected"
        else:
            decision = "Borderline - Requires Manual Human Review"

        set_last_evaluation({"decision": decision, "prob": prob, "inputs": inputs_dict, "applicant": data.model_dump()})

        # 4. تجهيز البرومبت والتقييم
        language = "ar" if arabic else "en"
        lines = evaluation_factors(data, cs_bin, inc_bin, language)
        if arabic:
            explanation = (
                f"نتيجة التقييم: {ARABIC_LABELS.get(decision, decision)}. يبلغ احتمال الموافقة {prob:.2f}%.\n"
                f"عوامل المخاطر: {lines['risk']}\nنقاط القوة: {lines['strength']}"
            )
        else:
            explanation = (
                f"Decision Status: {decision}. Approval probability: {prob:.2f}%.\n"
                f"Risk Evaluation: {lines['risk']}\nMitigating Strengths: {lines['strength']}"
            )

        return {
            "decision": decision,
            "probability": round(prob, 2),
            "llm_explanation": explanation,
        }

    return router