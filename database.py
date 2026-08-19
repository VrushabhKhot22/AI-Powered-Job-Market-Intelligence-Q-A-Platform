import pandas as pd
from sqlalchemy import create_engine

# 1. DATABASE CONNECTION: MySQL se judne ke liye
# apna database ka password dal password ki jagah
engine = create_engine("mysql+mysqlconnector://YOUR_DB_USER:YOUR_DB_PASSWORD@localhost:3306/YOUR_DATABASE_NAME")
# 2. LOAD CLEANED DATA: Cleaning script wali CSV uthao jisme ab ID aur Date fix hain
df_final = pd.read_csv('data/scraped_jobs_cleaned.csv')

try:
    # 3. SAVE: Naya final data MySQL table mein replace karein
    # Kyunki CSV mein poori history (append mode) maintain ho rahi hai, 
    # isliye 'replace' karna safe hai aur data loss nahi hoga.
    df_final.to_sql('fact_job_postings', con=engine, if_exists='replace', index=False)
    print(f"✅ Database Update Success! Total Jobs in History: {len(df_final)}")

except Exception as e:
    print(f"❌ Database Error: {e}")