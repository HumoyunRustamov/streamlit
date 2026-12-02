# Grafiklarni Intellektual Tahlil Qilish Tizimi

Multimodal LLM (**Google Gemini**) va **OpenCV** kompyuter ko‘rish texnologiyalari asosida grafiklar, diagrammalar va statistik tasvirlarni intellektual tahlil qilish platformasi.

## Asosiy Imkoniyatlar

- **OpenCV Tasvirga Ishlov Berish:** Asl holat, o‘lchamni o‘zgartirish (Resize), CLAHE kontrast oshirish, shovqinni tozalash (Gaussian / Non-Local Means Denoising) va keskinlashtirish (Sharpening).
- **Google Gemini Multimodal Tahlil:** `gemini-2.5-flash` va `gemini-2.5-pro` modellari orqali o‘zbek tilida tuzilmali 5-bandli ekspert tahlili.
- **Tajriba-Sinov Laboratoriyasi:** 6 ta ilmiy-amaliy sinov shartini (asl tasvir, o‘lcham, sun'iy shovqin, past kontrast, prompt taqqoslovi, tezlik o‘lchovi) bevosita tekshirish.
- **Avtomatik Test To‘plami:** `test_images/` papkasida 10 xil o‘zbekcha grafik (chiziqli, ustunli, doiraviy, maydonli, anomaliyali, shovqinli, past kontrastli va kichik o‘lchamli) avtomatik yaratiladi.
- **Hisobotlarni Eksport Qilish:** Natijalarni `.md`, `.txt`, `.json` va sinov jurnalini `.csv` / `.md` formatlarida yuklab olish.

## O‘rnatish va Ishga Tushirish (Windows PowerShell)

1. Loyiha papkasiga o‘ting:
```powershell
cd chart_analyzer
```

2. Virtual muhit yarating va faollashtiring:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

3. Kerakli kutubxonalarni o‘rnating:
```powershell
pip install -r requirements.txt
```

4. API kalitini sozlang:
`.env.example` faylidan nusxa olib `.env` faylini yarating va ichiga o‘zingizning `GEMINI_API_KEY` qiymatingizni yozing:
```powershell
Copy-Item .env.example .env
```
*(Shuningdek, ilova ichidagi yon panel — Sidebar orqali ham API kalitini xavfsiz kiritish mumkin.)*

5. Ilovani ishga tushiring:
```powershell
streamlit run app.py
```

## Loyiha Tuzilishi

```text
chart_analyzer/
├── app.py                      # Asosiy Streamlit interfeysi (3 ta bo'lim)
├── utils/
│   ├── __init__.py
│   ├── image_processor.py      # OpenCV ishlov berish va sun'iy buzish funksiyalari
│   ├── gemini_analyzer.py      # Google Gemini multimodal tahlil va kechikish o'lchovi
│   └── chart_generator.py      # 10 ta o'zbekcha test grafik generatsiyasi
├── test_images/                # Avtomatik yaratiladigan test grafiklari
├── outputs/                    # Saqlangan tahlil hisobotlari
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

