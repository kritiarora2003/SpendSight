import pdfplumber
import pandas as pd
import os
import re
from datetime import datetime

def clean_amount(val):
    if not val or pd.isna(val):
        return 0.0
    if isinstance(val, str):
        val = val.replace(',', '').strip()
        if not val:
            return 0.0
    try:
        return float(val)
    except Exception:
        return 0.0

def extract_merchant(description):
    desc = description.upper()
    if 'UPI-' in desc:
        parts = desc.split('-')
        if len(parts) > 1:
            return parts[1].strip()
    if 'POS ' in desc:
        return desc.split('POS ')[1].split(' ')[0]
    return description.strip()

def parse_pdf(file_path, password=""):
    transactions = []
    
    with pdfplumber.open(file_path, password=password) as pdf:
        for page in pdf.pages:
            tables = page.extract_tables()
            for table in tables:
                for row in table:
                    # HDFC format: ['Date', 'Narration', 'Chq. / Ref No.', 'Value Date', 'Withdrawal Amount', 'Deposit Amount', 'Closing Balance*']
                    if not row or len(row) < 7:
                        continue
                    
                    date_str = row[0]
                    if not date_str or date_str == 'Date':
                        continue
                    
                    try:
                        # Attempt to parse date to ensure it's a valid row
                        dt = datetime.strptime(date_str.strip(), '%d/%m/%Y')
                    except ValueError:
                        continue
                        
                    description = row[1].replace('\n', ' ') if row[1] else ''
                    debit = clean_amount(row[4])
                    credit = clean_amount(row[5])
                    
                    amount = credit - debit
                    t_type = "Credit" if amount > 0 else "Debit"
                    
                    transactions.append({
                        'date': date_str.strip(),
                        'description': description.strip(),
                        'merchant': extract_merchant(description),
                        'amount': abs(amount),
                        'type': t_type,
                        'month': dt.month,
                        'year': dt.year,
                    })

    return pd.DataFrame(transactions)

def scan_and_parse_directory(directory_path, password=""):
    all_dfs = []
    if os.path.exists(directory_path):
        for filename in os.listdir(directory_path):
            if filename.lower().endswith('.pdf'):
                file_path = os.path.join(directory_path, filename)
                try:
                    df = parse_pdf(file_path, password=password)
                    if not df.empty:
                        all_dfs.append(df)
                    print(f"Successfully parsed: {filename}")
                except Exception as e:
                    print(f"Error parsing {filename}: {e}")
                    
    if all_dfs:
        return pd.concat(all_dfs, ignore_index=True)
    return pd.DataFrame()
