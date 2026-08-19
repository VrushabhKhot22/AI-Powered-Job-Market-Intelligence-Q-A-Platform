from flask import Flask, request, jsonify, render_template
import pandas as pd
from google import genai

app = Flask(__name__)
df = pd.read_csv("data/scraped_jobs_raw.csv").fillna("Not Disclosed")
client = genai.Client(api_key=" your api key ")

@app.route("/")
def home():
    return render_template("ai_chat.html")

@app.route("/ask", methods=["POST"])
def ask_ai():
    q = request.json.get("question", "").strip()
    if not q:
        return jsonify({"error": "Question is required"}), 400

    low = q.lower()
    data = df.copy()

    # Fresher / entry-level filter
    if any(x in low for x in ["fresher", "freshers", "entry level"]):
        text = data[["Job_Title", "Description"]].astype(str).agg(
            " ".join, axis=1
        ).str.lower()
        data = data[text.str.contains(
            r"fresher|entry[\s-]?level|0\s*[-–]?\s*[12]|1\s*[-–]?\s*2",
            regex=True
        )]

    # Salary questions
    salary_q = any(x in low for x in [
        "salary", "highest", "lowest", "package", "ctc", "pay"
    ])

    if salary_q:
        data = data[data["Salary"] != "Not Disclosed"].copy()

        data["salary_num"] = pd.to_numeric(
            data["Salary"].astype(str).str.replace(
                r"[^\d.]", "", regex=True
            ),
            errors="coerce"
        )

        data = data.dropna(subset=["salary_num"])
        data = data.sort_values(
            "salary_num",
            ascending="lowest" in low
        ).head(30)

    else:
        text = data[
            ["Job_Title", "Company", "Location", "Description"]
        ].astype(str).agg(" ".join, axis=1).str.lower()

        stop = {
            "what", "which", "who", "are", "is", "the",
            "for", "and", "with", "from", "in", "on", "to"
        }
        words = [w for w in low.split() if len(w) > 2 and w not in stop]

        data = data[
            text.apply(lambda x: any(w in x for w in words))
        ].head(30)

    if data.empty:
        return jsonify({
            "answer": "• The provided data does not support this question."
        })

    jobs = data[
        ["Job_Title", "Company", "Location", "Salary", "Description"]
    ].to_string(index=False)

    prompt = f"""You are a Pune Job Market Assistant.

Answer the user's question ONLY using the provided records.

Question: {q}

Important:
- Python has already selected the relevant records.
- For salary questions, records are already sorted by salary.
- Do NOT recalculate, reorder, or choose records outside the provided data.
- Use the original Salary value exactly as provided.
- Do not invent information.
- For fresher questions, mention only explicitly supported fresher jobs.
- Always give actual company names, roles and skills when available.
- Use • as the only bullet.
- No markdown or *.
- Maximum 2-4 relevant emojis.
- Never use "...".
- If the records do not support the answer, clearly say so.

Provided Records:
{jobs}
"""

    try:
        response = client.models.generate_content(
            model="gemini-3.1-flash-lite",
            contents=prompt
        )
        return jsonify({"answer": response.text.strip()})

    except Exception as e:
        print("AI ERROR:", e)
        return jsonify({
            "error": "AI service temporarily unavailable."
        }), 500

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)