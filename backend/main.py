# backend/main.py
from fastapi.staticfiles import StaticFiles
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Dict
import os
import re
from difflib import get_close_matches
from openai import OpenAI

app = FastAPI(title="AI Health Assistant API")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY environment variable is not set")

client = OpenAI(api_key=OPENAI_API_KEY)


# In-memory FAQ store for fallback (optional)
faq_store: Dict[str, str] = {
    "What are common cold symptoms?": "Common cold symptoms include sneezing, runny or stuffy nose, sore throat, cough, mild fatigue, and sometimes low-grade fever.",
    "How can I prevent the flu?": "Get the annual flu vaccine, practice good hand hygiene, avoid close contact with sick individuals, and keep your immune system strong with proper nutrition and rest.",
    "What foods are good for boosting immunity?": "Foods rich in vitamin C (citrus fruits, bell peppers), vitamin D (fatty fish, fortified foods), zinc (nuts, seeds, legumes), and antioxidants (berries, green tea) can help support immune function.",
    "Is it safe to take antibiotics for a cold?": "No, antibiotics do not work against viral infections like the common cold. They should only be used for bacterial infections as prescribed by a healthcare professional.",
    "What should I do if I have a fever?": "Stay hydrated, rest, and use over-the-counter fever reducers like acetaminophen or ibuprofen if needed. Seek medical attention if the fever is very high or persists more than 3 days.",
    "Can I use telemedicine for a health consultation?": "Yes, telemedicine allows you to consult with a licensed healthcare provider remotely via video, phone, or secure messaging. It's convenient for routine check‑ins, minor ailments, and follow‑ups."
}

HEALTH_KEYWORDS = [
    "symptom", "disease", "condition", "treatment", "medication", "drug", "prescription",
    "doctor", "hospital", "clinic", "health", "flu", "cold", "fever", "cough",
    "sore throat", "headache", "nausea", "vomiting", "diarrhea", "vaccine", "immune",
    "mental health", "anxiety", "depression", "pain", "injury", "allergy", "asthma",
    "diabetes", "blood pressure", "heart", "stroke", "cancer", "infection", "virus",
    "bacteria", "skin", "rash", "itch", "fatigue", "tired",
    "weight", "diet", "nutrition", "blood sugar", "cholesterol", "heart disease",
    # Everyday ways people describe feeling unwell (this is what "hey i feel sick"
    # was missing entirely) plus a few more common care-related terms
    "sick", "ill", "illness", "unwell", "hurt", "hurts", "ache", "aches", "aching",
    "sore", "dizzy", "nauseous", "medicine", "pills", "surgery", "therapy",
    "appointment", "checkup", "diagnosis", "diagnose", "recovery",
]

# Keywords that are a single word (no spaces) - these are the ones we can
# reasonably fuzzy-match against, to tolerate typos like "diabets"
_SINGLE_WORD_KEYWORDS = [k for k in HEALTH_KEYWORDS if " " not in k]

def is_health_related(question: str, fuzzy_cutoff: float = 0.82) -> bool:
    # Normalise for case-insensitive matching
    q = question.lower()

    # 1. Direct substring match - handles multi-word phrases like "blood pressure"
    if any(keyword in q for keyword in HEALTH_KEYWORDS):
        return True

    # 2. Fuzzy per-word match - tolerates typos like "diabets" -> "diabetes"
    #    or "tak cere" (skipped, too short/generic to fuzzy-match safely)
    for word in re.findall(r"[a-z']+", q):
        if len(word) > 3 and get_close_matches(word, _SINGLE_WORD_KEYWORDS, n=1, cutoff=fuzzy_cutoff):
            return True

    return False

class QARequest(BaseModel):
    question: str

class QAResponse(BaseModel):
    question: str
    answer: str

def get_fallback_answer(question: str) -> str:
    return "I’m sorry, I’m not able to provide a reliable health answer for that question."

@app.post("/qa", response_model=QAResponse)
def answer_health_question(payload: QARequest):
    if not is_health_related(payload.question):
        return {"question": payload.question, "answer": "I’m sorry, I can only help with health‑related questions."}
    try:
        response = client.chat.completions.create(
            # gpt-3.5-turbo is deprecated and OpenAI shuts it down Oct 23, 2026 -
            # gpt-5-mini is the current cost-efficient replacement. Double check
            # OpenAI's model list before you ship, since this moves fast.
            model="gpt-5-mini",
            messages=[
                {"role": "system", "content": "You are a helpful health assistant. Provide concise, factual answers limited to health topics. Keep responses under 200 words."},
                {"role": "user", "content": payload.question}
            ],
            temperature=0.7,
            max_completion_tokens=256,
        )
        answer = response.choices[0].message.content.strip()
        return {"question": payload.question, "answer": answer}
    except Exception as e:
        return {"question": payload.question, "answer": f"Error contacting AI service: {str(e)}"}

# Mount static files (HTML, CSS, JS) at the root
@app.get("/")
def serve_homepage():
    return FileResponse("static/index.html")

app.mount("/static", StaticFiles(directory="static"), name="static")
