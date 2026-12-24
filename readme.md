**🥗 NutriScanHealth**

*Prescription-aware food safety recommendations*

NutriScanHealth is a web application that helps users check whether a food is suitable for them, based on their prescription.

---

**✨ Key Features**

- Extracts text from prescriptions
- Gathers food and ingredient information through web scraping
- Uses a RAG-based engine to give food safety recommendations
- Simple web interface built with Flask

---

**🛠️ Tech Stack**

Python · Flask · RAG · NLP · Web Scraping · HTML

---

**📂 Project Structure**

| File | Purpose |
|---|---|
| `app.py` | Flask application and routes |
| `text_extractor.py` | Text extraction from prescriptions |
| `web_scraper.py` | Food data collection |
| `rag_engine.py` | Recommendation logic |
| `models.py` | Data models |

---

**🚀 Getting Started**

    git clone https://github.com/jeevannc2017-ship-it/NutriScanHealth.git
    cd NutriScanHealth
    pip install -r requirements.txt
    python main.py

Then open `http://127.0.0.1:5000` in your browser.

---

**📄 Research**

Related paper on prescription-aware food safety recommendations, co-authored and published in JAAFR (Dec 2025).

---

**⚠️ Disclaimer**

This is an academic project and not a substitute for medical advice.
