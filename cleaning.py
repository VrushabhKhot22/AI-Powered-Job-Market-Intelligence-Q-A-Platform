import pandas as pd
from datetime import datetime
import os
import re  # explanation baki h
import numpy as np # ye bhi 

# 1. LOAD: Data uthao
df = pd.read_csv('data/scraped_jobs_raw.csv')

# --- 🟢 SKILLS NIKALNE KA SIMPLE TARIKA ---

# Humne ek function banaya jo description ko check karega
def check_skills(desc):
    desc = str(desc).lower()
    found = []
    if 'python' in desc: found.append('Python')
    if 'sql' in desc: found.append('SQL')
    if 'power bi' in desc: found.append('Power BI')
    if 'excel' in desc: found.append('Excel')
    if 'tableau' in desc: found.append('Tableau')
    
    # Comma ki jagah dash '-' use kar rahe hain taaki quotes na aayein
    return " - ".join(found) if found else "General Analyst"

# AB YE HAI MAGIC LINE: Jo poore column par function chala degi
df['Skills'] = df['Description'].apply(check_skills)

# --- 🔵 SALARY CLEAN KARNA ---   new update naya code 
def clean_salary(sal):
    sal = str(sal)

    if "Not Disclosed" in sal:
        return np.nan, np.nan, np.nan

    numbers = re.findall(r'[\d,]+(?:\.\d+)?', sal)
    numbers = [float(x.replace(',', '')) for x in numbers]

    minimum = numbers[0]
    maximum = numbers[1] if len(numbers) > 1 else numbers[0]

    if "month" in sal.lower():
        minimum *= 12
        maximum *= 12

    average = (minimum + maximum) / 2

    return minimum, maximum, average


df[['Salary_Min', 'Salary_Max', 'Salary_Avg']] = df['Salary'].apply(
    lambda x: pd.Series(clean_salary(x))
)

# # --- 🔵 SALARY CLEAN KARNA ---     # new update isko remove kr diya h
# def estimate_logic(row):
#     sal = str(row['Salary'])
#     if "Not Disclosed" not in sal:
#         return sal.replace('₹', '').replace(',', '')
    
#     # "Not Disclosed" hai toh skills ke hisaab se estimate (Pune Market)
#     val = 450000 
#     if 'Python' in row['Skills']: val += 100000
#     if 'SQL' in row['Skills']: val += 50000
#     if 'Power BI' in row['Skills']: val += 50000
#     return f"{val} (Est.)"

# df['Salary_Clean'] = df.apply(estimate_logic, axis=1) 


# --- 🔴  COLUMNS HATANA jinka use nahi hai AUR QUOTES FIX KARNA ---

# Job_Title aur Location mein se bhi comma hata kar dash laga rahe hain
df['Job_Title'] = df['Job_Title'].str.replace(',', ' -', regex=False)
df['Location'] = df['Location'].str.replace(',', ' -', regex=False)

# Sabhi columns check karke duplicates hatao (No column mention)
# ⚠️ UPDATE: Scraped_Date ko bhi check karenge taaki history delete na ho
df = df.drop_duplicates(subset=['Job_Title', 'Company', 'Location', 'Scraped_Date'])

# ✨ NAYA UPDATE: Scraped_Date aur ID ko CSV mein permanent add karna
# NOTE: Ab hum 'Scraped_Date' scraper se le rahe hain, isliye niche wali line hatayi hai
# df['Scraped_Date'] = datetime.now().strftime('%Y-%m-%d')  <-- Ye ab zaroorat nahi

# 🔥 ID REPEAT FIX: Pehle index reset karenge taaki duplicates hatne ke baad ID serial mein aaye (1,2,3...)
# Isse teri ID wali problem solve ho jayegi
df = df.reset_index(drop=True)
df.insert(0, 'id', range(1, len(df) + 1))

df = df.drop(columns=['Description'])  # ye bhi
# df = df.rename(columns={'Salary_Clean': 'Salary'})  # new update isko remove kr diya h

# 2. SAVE
df.to_csv('data/scraped_jobs_cleaned.csv', index=False)

print("✅ Bhai, ID aur Date CSV mein lock ho gaye! Ab dashboard crash nahi hoga.")