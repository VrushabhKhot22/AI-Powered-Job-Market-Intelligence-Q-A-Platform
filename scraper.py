import undetected_chromedriver as uc # Naya "Ghost" driver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys # Popup hatane ke liye naya import
import time
import pandas as pd
import os # Naya import file check karne ke liye
from datetime import datetime # Naya import date dalne ke liye
import re # iski explanation baki h

# 1. SETTINGS: Browser ko batana ki kaise khulna hai
options = uc.ChromeOptions()
options.add_argument('--window-size=1300,1000') # Isse window side mein khulegi
options.add_argument('--disable-notifications') # Beech mein koi pop-ups nahi aayenge

# 2. DRIVER: Robot (Driver) ko start karna
driver = uc.Chrome(options=options,version_main=151)

# 3. STORAGE: Saari jobs store karne ke liye ek khali list
all_jobs = [] 

# 🔥 ADDITIONAL UPDATE: Sirf 2 main keywords use kar rahe hain fast results ke liye
keywords = ["Data Analyst", "Business Analyst"]

try:
    # 4. LOOP: Alag-alag keywords ke liye search karna
    for query in keywords:
        url = f"https://in.indeed.com/jobs?q={query.replace(' ', '+')}&l=Pune"
        print(f"🔍 Bhai, '{query}' wali jobs ka deep data nikal raha hoon...")
        
        driver.get(url) # Website kholo
        
        # Pehla wait taaki page load ho
        time.sleep(8) 

        # 5. EXTRACTION: Saare job boxes ko dhoondo (Multiple Selectors Support)
        # ⚡ PRO TRICK: Page ko niche tak scroll karo taaki saari jobs load ho jayein
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(3) 

        job_cards = driver.find_elements(By.CLASS_NAME, 'resultContent')
        if not job_cards:
            job_cards = driver.find_elements(By.CLASS_NAME, 'job_seen_beacon')
        if not job_cards:
            job_cards = driver.find_elements(By.CSS_SELECTOR, 'td.resultContent, div.cardOutline')

        # 🔥 ADDITIONAL UPDATE: Agar Cloudflare ya captcha aaya toh manual verification prompt
        if not job_cards:
            print("⚠️ Browser check karo! Agar Cloudflare/CAPTCHA dikh raha hai toh manually solve karo...")
            input("Solve karke jab browser mein JOBS DIKHNE LAGEIN, tab yahan ENTER dabao...") 
            time.sleep(3) 
            job_cards = driver.find_elements(By.CLASS_NAME, 'resultContent')
            if not job_cards:
                job_cards = driver.find_elements(By.CLASS_NAME, 'job_seen_beacon')
            if not job_cards:
                job_cards = driver.find_elements(By.CSS_SELECTOR, 'td.resultContent, div.cardOutline')


        
        for job in job_cards:
            try:
                # 🛠️ NAYA UPDATE: Card ko view mein laana taaki click fail na ho
                driver.execute_script("arguments[0].scrollIntoView();", job)
                time.sleep(0.5)

                # Har box ke andar se details nikaalo (Robust Fallbacks)
                try:
                    title = job.find_element(By.CSS_SELECTOR, 'h2, h3, a').text.strip()
                except:
                    title = "N/A"

                try:
                    company = job.find_element(By.CSS_SELECTOR, 'span[data-testid="company-name"], span.companyName').text
                except:
                    company = "N/A"

                try:
                    location = job.find_element(By.CSS_SELECTOR, 'div[data-testid="text-location"], div.companyLocation').text
                except:
                    location = "Pune"
                
                # 🛠️ UPDATED: Salary nikalne ka robust logic # iski explanation bhi baki h
                try:
                    card_text = job.text.replace("\n", " ")
                    salary_match = re.search(
                    r'(?i)(?:up to\s+)?₹\s*[\d,]+'
                    r'(?:\s*-\s*₹\s*[\d,]+)?'
                    r'\s*(?:a\s+year|a\s+month|per\s+year|per\s+month|year|month)',
                    card_text
                    )

                    if salary_match:
                        salary = salary_match.group(0).strip()

                    else:
                        salary = "Not Disclosed"

                except:
                    salary = "Not Disclosed"

                # 🛠️ NAYA UPDATE: Click karke Description nikalna (Skills ke liye)
                try:
                    job.click()
                    time.sleep(2) # Description load hone ka wait
                    driver.find_element(By.TAG_NAME, 'body').send_keys(Keys.ESCAPE)
                    description = driver.find_element(By.ID, 'jobDescriptionText').text.replace('\n', ' ').strip()
                except:
                    description = "Description not found"

                all_jobs.append({
                    'Job_Title': title, 
                    'Company': company, 
                    'Location': location,
                    'Salary': salary,           # Naya field
                    'Description': description, # Naya field
                    'Scraped_Date': datetime.now().strftime('%d-%m-%Y') # Aaj ki date
                })
            except:
                continue
        
        print(f"Ab tak total {len(all_jobs)} jobs mil chuki hain.")

    # 6. SAVE: Saara data CSV file mein bhar do (AB APPEND MODE MEIN)
    if all_jobs:
        df = pd.DataFrame(all_jobs)
        file_path = 'data/scraped_jobs_raw.csv'
        
        # Folder check (Just in case)
        if not os.path.exists('data'):
            os.makedirs('data')
        
        # 🚨 Check karo ki file pehle se hai ya nahi
        if not os.path.isfile(file_path):
            df.to_csv(file_path, index=False) # Pehli baar header ke saath save karo
            print(f"Nayi file banayi: {file_path}")
        else:
            # Naya data purani file ke niche chipkao (mode='a')
            df.to_csv(file_path, mode='a', index=False, header=False)
            print(f"Data purani file mein append (add) kar diya gaya hai.")

        print(f"\n🔥 MUBARAK HO! Salary aur Description ke sath total {len(all_jobs)} NAYI jobs save ho gayi hain.")
    else:
        print("❌ Koi nayi job nahi mili, isliye file update nahi hui.")

finally:
    # 7. EXIT: Browser cleanup without WinError 6 warning
    try:
        driver.service.process.kill() # Direct process kill
    except:
        pass

    

    