import pandas as pd
from sqlalchemy import create_engine, text
from google import genai
from datetime import datetime
import os

ANALYSIS_DATE = datetime.now().strftime("%d-%m-%Y")
# RAW DATA
df = pd.read_csv("data/scraped_jobs_raw.csv")
df["Date_Parsed"] = pd.to_datetime(df["Scraped_Date"], dayfirst=True, errors="coerce")
date = datetime.strptime(ANALYSIS_DATE, "%d-%m-%Y").date()
df = df[df["Date_Parsed"].dt.date == date]
jobs_data = df[["Job_Title","Company","Location","Salary","Description","Scraped_Date"]].to_string(index=False)

# DATABASE
engine = create_engine("mysql+mysqlconnector://YOUR_DB_USER:YOUR_DB_PASSWORD@localhost:3306/YOUR_DATABASE_NAME")
with engine.begin() as conn:
    conn.execute(text("""CREATE TABLE IF NOT EXISTS ai_market_trends (
        id INT PRIMARY KEY, Analysis_Date VARCHAR(20), Hiring_Momentum TEXT,
        Emerging_Skill TEXT, Hiring_Pattern TEXT, Market_Alert TEXT)"""))
    prev = conn.execute(text("""SELECT Hiring_Momentum, Emerging_Skill, Hiring_Pattern, Market_Alert
        FROM ai_market_trends ORDER BY id DESC LIMIT 1""")).fetchone()
previous_trends = "\n".join(prev) if prev else "No previous trends available."

# GEMINI
client = genai.Client(api_key="your api key")

prompt = f"""Generate exactly four detailed but concise insights:
1. Hiring Momentum
2. Emerging Skill
3. Hiring Pattern
4. Market Alert

Use only the provided data. Do not invent information.
Do not claim trends unless supported by the data.
Use the original Salary field for salary insights.
Do not estimate salaries when Salary is "Not Disclosed".

Each insight must contain exactly 5 short sentences.
Each sentence must contain approximately 13-14 words.
Each sentence must appear on a separate new line with bullet point like "•" only.
Use relevant emojis in sentences wherever required, maximum 2 emojis in each insight.
Keep sentences short, meaningful and practical.
Focus on meaningful patterns rather than repeating simple dashboard metrics.

STRICT OUTPUT FORMAT:

HIRING_MOMENTUM:
• Sentence 1
• Sentence 2
• Sentence 3
• Sentence 4
• Sentence 5

EMERGING_SKILL:
• Sentence 1
• Sentence 2
• Sentence 3
• Sentence 4
• Sentence 5

HIRING_PATTERN:
• Sentence 1
• Sentence 2
• Sentence 3
• Sentence 4
• Sentence 5

MARKET_ALERT:
• Sentence 1
• Sentence 2
• Sentence 3
• Sentence 4
• Sentence 5

Do not use ##, ### or numbered lists.
Return only these four sections.

Today's raw job data:
{jobs_data}

Previous market trends:
{previous_trends}"""

response = client.models.generate_content(model="gemini-3.1-flash-lite", contents=prompt)
output = response.text.strip()
sections = ["HIRING_MOMENTUM","EMERGING_SKILL","HIRING_PATTERN","MARKET_ALERT"]
insights = {}

for i, section in enumerate(sections):
    start = output.find(section + ":") + len(section) + 1
    end = output.find(sections[i + 1] + ":") if i < 3 else len(output)
    insights[section] = output[start:end].strip()

# SAVE
with engine.begin() as conn:
    exists = conn.execute(text(
        "SELECT COUNT(*) FROM ai_market_trends WHERE Analysis_Date=:d"
    ), {"d": ANALYSIS_DATE}).scalar()

    if not exists:
        last_id = conn.execute(text(
            "SELECT COALESCE(MAX(id),0) FROM ai_market_trends")).scalar()
        conn.execute(text("""INSERT INTO ai_market_trends
            VALUES (:id,:d,:m,:s,:p,:a)"""), {
            "id": last_id + 1, "d": ANALYSIS_DATE,
            "m": insights["HIRING_MOMENTUM"], "s": insights["EMERGING_SKILL"],
            "p": insights["HIRING_PATTERN"], "a": insights["MARKET_ALERT"]})

print("🤖 AI Market Trend Analysis saved successfully!")
print("\nHiring Momentum:\n", insights["HIRING_MOMENTUM"])
print("\nEmerging Skill:\n", insights["EMERGING_SKILL"])
print("\nHiring Pattern:\n", insights["HIRING_PATTERN"])
print("\nMarket Alert:\n", insights["MARKET_ALERT"])