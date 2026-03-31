from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import os
from dotenv import load_dotenv
from openai import OpenAI
from google import genai

# 🔥 DEBUG
print("🔥 FINAL FILE RUNNING 🔥")

# Load env variables
load_dotenv()

# 🔵 OpenAI setup
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# 🟢 Gemini setup
gemini_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# FastAPI app
app = FastAPI()

# CORS (IMPORTANT)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request schema
class Query(BaseModel):
    question: str
    tone: str

# Serve frontend
@app.get("/")
def home():
    return FileResponse("index.html")

# API route
@app.post("/ask")
def ask(q: Query):
    try:
        prompt = f"Answer in a {q.tone} tone: {q.question}"

        # 🔵 ChatGPT
        try:
            gpt_response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}]
            )
            chatgpt_answer = gpt_response.choices[0].message.content
        except Exception as e:
            chatgpt_answer = f"ChatGPT error: {str(e)}"

        # 🟢 Gemini
        try:
            gemini_response = gemini_client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )
            gemini_answer = gemini_response.text
        except Exception as e:
            gemini_answer = f"Gemini error: {str(e)}"

        return {
            "chatgpt": chatgpt_answer,
            "gemini": gemini_answer,
            "third_llm": "coming soon"
        }

    except Exception as e:
        print("ERROR:", str(e))
        return {
            "chatgpt": str(e),
            "gemini": str(e),
            "third_llm": str(e)
        }