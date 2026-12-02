"""Google Gemini Multimodal LLM bilan grafik tahlili va kechikish o‘lchovi."""

from __future__ import annotations

import time
from typing import Any

import numpy as np
from google import genai
from google.genai import types

from utils.image_processor import image_to_png_bytes

PROMPT_MODES: list[str] = [
    "Mukammal tuzilmali tahlil (Tavsiya etiladi)",
    "Qisqa umumiy tavsif (Oddiy prompt)",
    "Maxsus foydalanuvchi savoli",
]

STRUCTURED_SYSTEM_PROMPT = """Siz grafiklar, diagrammalar va statistik tasvirlarni chuqur tahlil qiluvchi katta ma'lumotlar tahlilchisisiz (Senior Data Analyst).
Barcha javoblaringizni faqat aniq, ravon va ilmiy-uslubiy o‘zbek tilida (lotin yozuvida) taqdim eting.

Har bir grafikni quyidagi 5 ta majburiy bo‘lim asosida tuzilmali tarzda tahlil qiling:
### 1. Grafik turi va o‘qlar tavsifi
- Grafik turi (chiziqli, ustunli, doiraviy, maydonli va h.k.), X va Y o‘qlari nomi, o‘lchov birliklari va legenda.
### 2. Asosiy o‘zgarish tendensiyasi
- Umumiy o‘sish, pasayish, davriylik yoki barqarorlik bosqichlari.
### 3. Maksimum va minimum ko‘rsatkichlar
- Eng yuqori va eng past qiymatlar, ularning aniq nuqtalari (vaqti yoki toifasi).
### 4. Anomaliyalar va keskin burilishlar
- Kutilmagan sakrashlar, pasayishlar yoki odatiy trenddan chetga chiqishlar (agar mavjud bo‘lmasa, buni qayd eting).
### 5. Yakuniy tahliliy xulosa va foydalanuvchi savoliga javob
- Qisqa strategik xulosa hamda foydalanuvchi bergan qo‘shimcha savolga aniq javob.

Tasvirdagi raqamlarni imkon qadar aniq o‘qing; agar tasvir xira bo‘lsa, taxminiy oraliqni halol ko‘rsating."""

SIMPLE_SYSTEM_PROMPT = """Siz grafik tasvirlarini qisqacha izohlovchi yordamchisiz.
Javobni faqat o‘zbek tilida (lotin yozuvida) 3-4 ta qisqa gap bilan yozing. Grafik nimani ko‘rsatishi va asosiy natijani ayting."""

CUSTOM_SYSTEM_PROMPT = """Siz grafiklar bo‘yicha ekspert maslahatchisiz.
Javobni faqat o‘zbek tilida (lotin yozuvida) yozing va faqat foydalanuvchi bergan aniq savolga grafikdagi ma'lumotlarga tayangan holda javob bering."""


def _build_prompts(prompt_mode: str, user_query: str) -> tuple[str, str]:
    clean_query = user_query.strip()
    if prompt_mode == PROMPT_MODES[0]:
        question = (
            clean_query
            if clean_query
            else "Grafikdagi barcha asosiy ko‘rsatkichlar va tendensiyalarni to‘liq tahlil qilib ber."
        )
        return STRUCTURED_SYSTEM_PROMPT, f"Foydalanuvchi so‘rovi: {question}"

    if prompt_mode == PROMPT_MODES[1]:
        question = clean_query if clean_query else "Ushbu grafikni qisqacha tavsiflab ber."
        return SIMPLE_SYSTEM_PROMPT, question

    question = (
        clean_query
        if clean_query
        else "Grafikdagi eng muhim fakt va raqamlarni ajratib ko‘rsat."
    )
    return CUSTOM_SYSTEM_PROMPT, f"Savol: {question}"


def analyze_chart_with_gemini(
    image_rgb: np.ndarray,
    api_key: str,
    model_name: str = "gemini-2.5-flash",
    prompt_mode: str = PROMPT_MODES[0],
    user_query: str = "",
) -> dict[str, Any]:
    """Tasvirni Google Gemini API orqali tahlil qiladi va natija hamda vaqtni qaytaradi."""
    if not api_key or not api_key.strip():
        return {
            "text": "",
            "latency_sec": 0.0,
            "model": model_name,
            "prompt_mode": prompt_mode,
            "error": "GEMINI_API_KEY topilmadi. Iltimos, .env faylini sozlang yoki yon paneldan API kalitini kiriting.",
        }

    system_prompt, user_prompt = _build_prompts(prompt_mode, user_query)
    png_bytes = image_to_png_bytes(image_rgb)

    start_time = time.perf_counter()
    try:
        client = genai.Client(api_key=api_key.strip())
        response = client.models.generate_content(
            model=model_name,
            contents=[
                types.Part.from_bytes(data=png_bytes, mime_type="image/png"),
                user_prompt,
            ],
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0.2,
            ),
        )
        latency_sec = round(time.perf_counter() - start_time, 3)
        text = (response.text or "").strip()
        if not text:
            return {
                "text": "",
                "latency_sec": latency_sec,
                "model": model_name,
                "prompt_mode": prompt_mode,
                "error": "Model bo‘sh javob qaytardi. Iltimos, qayta urinib ko‘ring.",
            }
        return {
            "text": text,
            "latency_sec": latency_sec,
            "model": model_name,
            "prompt_mode": prompt_mode,
            "error": None,
        }
    except Exception as exc:
        latency_sec = round(time.perf_counter() - start_time, 3)
        err_msg = str(exc)
        if "API_KEY_INVALID" in err_msg or "401" in err_msg:
            friendly = "API kaliti noto‘g‘ri yoki faol emas. Iltimos, kalitni tekshiring."
        elif "429" in err_msg or "RESOURCE_EXHAUSTED" in err_msg:
            friendly = "So‘rovlar limiti (Quota) tugadi. Biroz kutib qayta urinib ko‘ring."
        else:
            friendly = f"Gemini API xatoligi yuz berdi: {err_msg}"

        return {
            "text": "",
            "latency_sec": latency_sec,
            "model": model_name,
            "prompt_mode": prompt_mode,
            "error": friendly,
        }

