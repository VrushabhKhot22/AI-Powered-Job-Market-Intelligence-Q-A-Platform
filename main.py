import subprocess
import time

def run_automation():
    print("🚀 Automation Shuru Ho Raha Hai...")

    print("\n🔍 Step 1: Scraping shuru ho rahi hai...")
    subprocess.run(["python", "scraper.py"])
    print("✅ Scraping Khatam!")

    time.sleep(2)

    print("\n🧹 Step 2: Cleaning aur Logic lagana shuru...")
    subprocess.run(["python", "cleaning.py"])
    print("✅ Data ekdum chamak gaya!")

    time.sleep(2)

    print("\n🗄️ Step 3: MySQL Database mein data bhej rahe hain...")
    subprocess.run(["python", "database.py"])
    print("✅ Database Refresh Success!")

    time.sleep(2)

    print("\n🤖 Step 4: AI Market Insights generate ho rahe hain...")
    subprocess.run(["python", "ai_insights.py"])
    print("✅ AI Insights Ready!")

    time.sleep(2)

    print("\n📈 Step 5: AI Market Trends generate ho rahe hain...")
    subprocess.run(["python", "ai_market_trends.py"])
    print("✅ AI Market Trends Ready!")

    print("\n" + "=" * 35)
    print("🎉 MUBARAK HO BHAI!")
    print("🔥 Complete End-to-End Pipeline Ready!")
    print("📊 Ab Power BI khol aur Refresh daba de.")
    print("=" * 35)

if __name__ == "__main__":
    run_automation()