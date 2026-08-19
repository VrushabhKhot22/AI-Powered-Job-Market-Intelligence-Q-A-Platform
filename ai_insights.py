import pandas as pd
from sqlalchemy import create_engine, text
from google import genai
from datetime import datetime

# 1. RAW DATA LOAD
df = pd.read_csv("data/scraped_jobs_raw.csv")

# 2. TODAY'S JOBS
today = datetime.now().strftime("%d-%m-%Y")
today_jobs = df[df["Scraped_Date"] == today]

# 3. DATA AI KO BHEJNA
jobs_data = today_jobs.to_string(index=False)

# 4. GEMINI
client = genai.Client(api_key="your api key")

prompt = f"""
You are an AI Market Intelligence Analyst.

Analyze today's raw job listings from the Pune job market.

Find the most useful patterns related to:
- Job roles
- Skills from job descriptions
- Salary information
- Companies
- Locations
- Opportunities for job seekers

Use only the provided data.
Do not invent information.
Do not estimate salaries when salary is "Not Disclosed".
Use the original Salary field for salary insights.

Generate a SHORT AI Market Summary for a Power BI dashboard.

STRICT OUTPUT RULES:
- Give exactly 3-4 points with bullet point like "*" only.
- Each bullet point must contain maximum 20-22 words.
- Keep every point short, clear and practical.
- Mention only the most important insights.
- 2-3 relevant emojis are allowed.
- Do not use headings or titles.
- Do not use ##, ### or numbered lists
- Do not use long explanations.
- Return only the bullet points.

Today's raw job data:

{jobs_data}
"""

# 5. AI SUMMARY
response = client.models.generate_content(model="gemini-3.1-flash-lite", contents=prompt)
summary = response.text.strip()

# 6. DATABASE
engine = create_engine("mysql+mysqlconnector://YOUR_DB_USER:YOUR_DB_PASSWORD@localhost:3306/YOUR_DATABASE_NAME")
with engine.begin() as conn:
    conn.execute(text("""
        CREATE TABLE IF NOT EXISTS ai_market_summary (
            id INT PRIMARY KEY,
            Summary_Date VARCHAR(20),
            AI_Summary TEXT
        )
    """))

    exists = conn.execute(text("SELECT COUNT(*) FROM ai_market_summary WHERE Summary_Date = :date"), {"date": today}).scalar()

    if exists == 0:
        last_id = conn.execute(text("SELECT COALESCE(MAX(id), 0) FROM ai_market_summary")).scalar()

        conn.execute(text("""
            INSERT INTO ai_market_summary (id, Summary_Date, AI_Summary)
            VALUES (:id, :date, :summary)
        """), {"id": last_id + 1, "date": today, "summary": summary})

print("🤖 Daily AI Market Summary saved successfully!")
print(summary)