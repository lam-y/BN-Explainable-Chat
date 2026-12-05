import json
import os
import re
import threading
from fastapi import APIRouter, Header
from pydantic import BaseModel
import requests
from .prompt_text import (
    ARABIC_LABELS,
    ADVICE_TASK,
    CHAT_PROMPT,
    GENERAL_TASK,
    REASON_TASK,
    format_profile,
)

router = APIRouter()

last_evaluation = {}
_ollama_lock = threading.Lock()

HUMAN_LABELS = {
    "credit_score": {0: "Very Poor (Subprime)", 1: "Poor", 2: "Good", 3: "Excellent"},
    "annual_income": {0: "Very Low", 1: "Low", 2: "Medium", 3: "High"},
    "existing_loans_count": {
        0: "No Debt Burden",
        1: "1 Active Loan",
        2: "2 Active Loans",
        3: "3+ Active Loans",
    },
    "num_dependents": {
        0: "No Dependents",
        1: "1 Dependent",
        2: "2 Dependents",
        3: "3+ Dependents",
    },
    "employment_status": {0: "Unemployed", 1: "Employed / Stable Income"},
    "financial_capacity": {
        0: "Low Financial Capacity",
        1: "Medium Financial Capacity",
        2: "High Financial Capacity",
    },
    "credit_worthiness": {
        0: "Poor Credit Worthiness (High Risk)",
        1: "Fair Credit Worthiness",
        2: "Excellent Credit Worthiness",
    },
}

REASON_KEYWORDS = (
    "why", "reason", "reject", "cause", "bottleneck",
    "لماذا", "سبب", "رفض",
)
ADVICE_KEYWORDS = (
    "improve", "advice", "mitigat", "chance", "fix", "recourse",
    "تحسين", "أحسن", "نصيحة", "تخفيف",
)


class ChatRequest(BaseModel):
    message: str


def set_last_evaluation(data):
    global last_evaluation
    last_evaluation = data


def _resolve_label(category, raw_value):
    if raw_value is None:
        return "Unknown"
    mapping = HUMAN_LABELS.get(category, {})
    if raw_value in mapping:
        return mapping[raw_value]
    try:
        return mapping.get(int(raw_value), "Unknown")
    except (ValueError, TypeError):
        return mapping.get(str(raw_value), "Unknown")


def _clean_arabic_response(text: str) -> str:
    cleaned = text.replace("**", "").strip()
    cleaned = re.sub(r"\n\s*\d+\s*[\.\-\)]?\s*$", "", cleaned).strip()

    if cleaned and cleaned[-1] not in (".", "!", "؟", "۔"):
        last_dot = cleaned.rfind(".")
        if last_dot > 40:
            cleaned = cleaned[:last_dot + 1]

    return cleaned.strip()


@router.post("/chat")
def chat_with_system(req: ChatRequest, accept_language: str = Header(default="en")):
    arabic = accept_language.lower().startswith("ar")
    user_raw_message = req.message.strip()
    message_lower = user_raw_message.lower()

    if not last_evaluation:
        if arabic:
            return {
                "response": "أدخل بيانات طلب القرض أولاً، ثم يمكنك طرح أسئلة حول نتيجة التقييم."
            }
        return {
            "response": "Welcome! Please navigate to the evaluation form, submit the applicant's financial data first, and I will be ready to discuss the hierarchical risk analysis with you here."
        }

    if not _ollama_lock.acquire(blocking=False):
        return {
            "response": (
                "يُرجى الانتظار ريثما يكتمل الرد السابق قبل إرسال سؤال جديد."
                if arabic
                else "Please wait for the current analysis response to finish before sending another question."
            )
        }

    parts = []
    response = ""

    try:
        evaluation = last_evaluation
        decision = evaluation["decision"]
        prob = float(evaluation.get("prob", 0.0))
        inputs = evaluation.get("inputs", {})

        readable_profile = {
            "Raw Credit Score Category": _resolve_label("credit_score", inputs.get("credit_score")),
            "Raw Income Category": _resolve_label("annual_income", inputs.get("annual_income")),
            "Existing Debt Burden": _resolve_label("existing_loans_count", inputs.get("existing_loans_count")),
            "Family Dependents": _resolve_label("num_dependents", inputs.get("num_dependents")),
            "Employment Status": _resolve_label("employment_status", inputs.get("employment_status")),
            "Financial Capacity Assessment": _resolve_label("financial_capacity", inputs.get("financial_capacity")),
            "Credit Worthiness Evaluation": _resolve_label("credit_worthiness", inputs.get("credit_worthiness")),
        }

        applicant = evaluation.get("applicant")
        if applicant:
            for label, field in (
                ("Raw Credit Score Category", "creditScore"),
                ("Raw Income Category", "income"),
                ("Existing Debt Burden", "existingLoans"),
                ("Family Dependents", "dependents"),
            ):
                value = applicant[field]
                band = readable_profile[label]
                readable_profile[label] = str(value) if field in ("existingLoans", "dependents") else (
                    f"{value} ({ARABIC_LABELS.get(band, band) if arabic else band})"
                )

        profile_json = format_profile(readable_profile, arabic)
        language = "ar" if arabic else "en"
        system_base_instruction = CHAT_PROMPT[language].format(
            prob=prob,
            decision=ARABIC_LABELS.get(decision, decision) if arabic else decision,
            profile_json=profile_json,
        )

        if any(keyword in message_lower for keyword in REASON_KEYWORDS):
            task = REASON_TASK
        elif any(keyword in message_lower for keyword in ADVICE_KEYWORDS):
            task = ADVICE_TASK
        else:
            task = GENERAL_TASK

        specific_prompt = task[language].format(
            system_base_instruction=system_base_instruction,
            user_raw_message=user_raw_message,
            prob=prob,
        )

        read_timeout = 75 if arabic else 60

        with requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3.2",
                "prompt": specific_prompt,
                "stream": True,
                "keep_alive": "15m",
                "options": {
                    **({"num_gpu": 0} if os.getenv("LOAN_CHAT_DEVICE") == "cpu" else {}),
                    "num_thread": 4,
                    "num_predict": 160 if arabic else 130,
                    "temperature": 0.25 if arabic else 0.1,
                    "top_p": 0.7 if arabic else 0.5,
                    "repeat_penalty": 1.1,
                },
            },
            stream=True,
            timeout=(5, read_timeout),
        ) as ollama_response:
            ollama_response.raise_for_status()
            for line in ollama_response.iter_lines():
                if not line:
                    continue
                chunk = json.loads(line)
                if "error" in chunk:
                    break
                parts.append(chunk.get("response", ""))
                if chunk.get("done"):
                    break

        response = "".join(parts).strip()
        if arabic and response:
            response = _clean_arabic_response(response)
    except requests.exceptions.Timeout:
        response = "".join(parts).strip()
        if arabic and response:
            response = _clean_arabic_response(response)
        if not response:
            response = (
                "انتهت مهلة إعداد الرد. يرجى المحاولة مجدداً."
                if arabic
                else "Analysis Timeout: The hierarchical risk inquiry exceeded acceptable execution limits under the current compute profile."
            )
    except Exception as e:
        response = "".join(parts).strip()
        if arabic and response:
            response = _clean_arabic_response(response)
        if not response:
            response = (
                "تعذّر الاتصال بنموذج اللغة."
                if arabic
                else f"LLM Connection Error: {str(e)}"
            )
    finally:
        _ollama_lock.release()

    return {"response": response}