import os
import argparse
from dotenv import load_dotenv
from db.database import init_db, insert_transactions
from parser.pdf_parser import scan_and_parse_directory
from ai.categorizer import batch_categorize

def main():
    load_dotenv()
    parser = argparse.ArgumentParser(description="SpendSight AI Pipeline")
    parser.add_argument('--bank-dir', type=str, default='bank', help='Directory containing PDF bank statements.')
    parser.add_argument('--password', type=str, default=os.getenv('YOUR_PDF_PASSWORD', ''), help='Password for opening the PDF files (or set YOUR_PDF_PASSWORD env var).')
    args = parser.parse_args()
    
    # 1. Init Database
    print("Initializing Database...")
    init_db()
    
    # 2. Extract Transactions from PDFs
    print(f"Scanning '{args.bank_dir}' for PDF statements...")
    transactions_df = scan_and_parse_directory(args.bank_dir, password=args.password)
    
    if transactions_df.empty:
        print("No transactions extracted. Please ensure PDFs exist and password is correct.")
        return
        
    print(f"Extracted {len(transactions_df)} transactions.")
    
    # 3. Categorize using Ollama
    print("Categorizing transactions with Ollama...")
    categorized_df = batch_categorize(transactions_df)
    
    # 4. Insert into DB (Ignoring duplicates)
    print("Saving to local SQLite database...")
    insert_transactions(categorized_df)
    
    print("\n✅ Pipeline completed successfully!")
    print("\nTo launch the dashboard, run:")
    print("streamlit run dashboard/app.py")

if __name__ == "__main__":
    main()
