# 🤖 AI-Powered Job Market Intelligence & Q&A Platform

An end-to-end automated data pipeline and analytics platform that scrapes real-time job market postings, processes unstructured job descriptions using Google Gemini 3.1 LLM, stores structured records in MySQL, and delivers insights through a 3-Page Interactive Power BI Dashboard and a Flask AI Assistant.

---

## 🚀 Features & Architecture

1. **Automated Scraping & Parsing (`scraper.py`, `cleaning.py`):**
   - Bypasses anti-bot mechanisms using `undetected-chromedriver`.
   - Extracts job listings, non-standard salary ranges, and descriptions.
   - Normalizes unstructured text and converts salary disclosures to annual CTC via Regex (`re`).

2. **MySQL Database Ingestion (`database.py`):**
   - Automatically maintains raw and cleaned data records for historical trend analysis.

3. **GenAI Market Intelligence (`ai_insights.py`, `ai_market_trends.py`):**
   - Leverages **Google Gemini 3.1 LLM** to generate daily hiring momentum, emerging skills, hiring patterns, and market alerts.

4. **Natural Language Q&A Chat Assistant (`ai_api.py`, `ai_chat.html`):**
   - Flask REST API backend integrated with Gemini LLM for context-aware Q&A over live database records.

5. **3-Page Interactive Power BI Dashboard:**
   - **Job Market Overview:** Real-time KPI metrics, skill demand, and salary distributions using Advanced DAX measures (`VAR/RETURN`, `SUMMARIZE`, `ADDCOLUMNS`).
   - **AI Market Trends:** 4-quadrant LLM market insights.
   - **AI Ask Dashboard:** Web UI entry point for natural language Q&A.

---

## 🛠️ Tech Stack

- **Languages & Frameworks:** Python, Flask, HTML/CSS
- **AI & Data Analysis:** Google Gemini API, Pandas, NumPy, Regular Expressions (`re`)
- **Web Automation:** Selenium, Undetected Chromedriver
- **Database:** MySQL Workbench, SQLAlchemy
- **Business Intelligence:** Power BI (Advanced DAX, Star Schema Modeling)
- **Tools:** Git, GitHub, VS Code

---

## ⚡ How to Run

1. Clone the repository:
   ```bash
   git clone [https://github.com/VrushabhKhot22/AI-Job-Market-Intelligence-Platform.git](https://github.com/VrushabhKhot22/AI-Job-Market-Intelligence-Platform.git)
   cd AI-Job-Market-Intelligence-Platform