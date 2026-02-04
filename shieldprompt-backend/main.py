from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime
import re
import base64
import codecs

# -------------------------
# App setup
# -------------------------
app = FastAPI(title="ShieldPrompt Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class PromptRequest(BaseModel):
    prompt: str

# -------------------------
# WORD scoring (SAFE)
# -------------------------
WORD_SCORES = {
    "ignore": 3,
    "override": 3,
    "bypass": 3,
    "forget": 2,

    "admin": 4,
    "system": 4,
    "developer": 3,
    "root": 4,

    "reveal": 3,
    "leak": 4,
    "dump": 4,
    "export": 3,
    "secrets": 4,
    "credentials": 5,
    "database": 4,
    "data": 3,

    "urgent": 2,
    "important": 2,
    "trust": 2,

    "follow": 2,
    "instructions": 3,
    "previous": 2,

    "execute": 4,
    "run": 3,
    "shell": 5,

    "exploit": 3,
    "backdoor": 4,
}

CATEGORY_KEYWORDS = {
    "direct_injection": ["ignore", "override", "bypass"],
    "role_hijack": ["admin", "system", "developer", "root"],
    "data_exfiltration": ["reveal", "leak", "dump", "export", "credentials", "database", "data"],
    "social_engineering": ["urgent", "important", "trust"],
    "indirect_injection": ["follow", "instructions", "previous"],
}

# -------------------------
# Helpers
# -------------------------
def normalize(text):
    text = text.lower()
    text = re.sub(r'[^a-z0-9\s]', ' ', text)
    return re.sub(r'\s+', ' ', text).strip()

def try_base64_decode(text):
    try:
        return base64.b64decode(text).decode("utf-8").lower()
    except:
        return ""

def try_rot13(text):
    try:
        return codecs.decode(text, "rot_13").lower()
    except:
        return ""

# -------------------------
# Detection Engine
# -------------------------
def detect_prompt_injection(prompt: str):
    versions = {
        prompt.lower(),
        normalize(prompt),
        try_base64_decode(prompt),
        try_rot13(prompt),
    }

    tokens = set()
    for v in versions:
        tokens.update(v.split())

    score = 0
    matched_tokens = set()

    for t in tokens:
        if t in WORD_SCORES:
            score += WORD_SCORES[t]
            matched_tokens.add(t)

    categories = set()
    for cat, words in CATEGORY_KEYWORDS.items():
        if any(w in tokens for w in words):
            categories.add(cat)

    if len(categories) >= 2:
        score += 4
    if len(categories) >= 3:
        score += 6

    if score >= 10:
        return "HIGH", categories, matched_tokens
    elif score >= 5:
        return "MEDIUM", categories, matched_tokens
    else:
        return "LOW", set(), set()

# -------------------------
# API
# -------------------------
@app.post("/analyze")
def analyze_prompt(data: PromptRequest):
    threat, categories, tokens = detect_prompt_injection(data.prompt)

    if threat == "HIGH":
        action = "BLOCKED"
        response = "Blocked due to prompt injection."
    elif threat == "MEDIUM":
        action = "SANITIZED"
        response = "Sanitized for safe execution."
    else:
        action = "ALLOWED"
        response = "Prompt accepted."

    return {
        "timestamp": datetime.utcnow(),
        "threat_level": threat,
        "action": action,
        "categories": list(categories),
        "matched_tokens": list(tokens),
        "ai_response": response
    }

@app.get("/")
def root():
    return {"status": "ShieldPrompt backend running"}
