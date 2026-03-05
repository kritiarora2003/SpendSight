# 💸 SpendSight — Personal Finance AI

**SpendSight** is a local, privacy-first AI tool designed to help you analyze your finances without your data ever leaving your machine. It ingests HDFC bank statement PDFs, extracts transactions, categorizes them using a local LLM, and provides interactive insights through a beautiful Streamlit dashboard.

---

## 🚀 How It Works

SpendSight operates in a modular pipeline to ensure data integrity and privacy:

1.  **PDF Parsing**: Using `pdfplumber`, the system scans the `bank/` directory for HDFC bank statement PDFs.
2.  **AI Categorization**: Transactions are processed through a local instance of **Ollama** running `llama3.1:8b`.
3.  **Local Storage**: All extracted and categorized data is stored in a local SQLite database (`spendsight.db`).
4.  **Interactive Dashboard**: A Streamlit interface provides visual breakdowns, trends, and AI-generated insights.

---

## 🛠️ Setup Instructions

### Prerequisites

*   **Python 3.9+**
*   **Ollama**: Install [Ollama](https://ollama.com/) and download the model:
    ```bash
    ollama pull llama3.1:8b
    ```

### 1. Clone & Install Dependencies

```bash
# Install required packages
pip install -r requirements.txt
```

### 2. Configure Environment

Create a `.env` file from the example and add your PDF password:

```bash
cp .env.example .env
```
Edit `.env` and set `YOUR_PDF_PASSWORD=your_actual_password`.

### 3. Ingest Your Data

Place your HDFC PDF statements in the `bank/` directory.

```bash
# The script will automatically load the password from .env
python main.py

# OR provide it directly via CLI (overrides .env)
python main.py --password YOUR_PDF_PASSWORD
```

### 4. Launch the Dashboard

```bash
streamlit run dashboard/app.py
```

---

## 📁 Project Structure

*   `main.py`: The entry point for the ingestion pipeline.
*   `bank/`: Place your PDFs here. (Ignored by Git for privacy).
*   `ai/`: Local AI categorization and insights logic.
*   `db/`: SQLite database schema.
*   `.env`: Local configuration secrets (Ignored by Git).
*   `requirements.txt`: Project dependencies.

---

## 🔒 Privacy

SpendSight is built with a **Privacy-First** philosophy.
*   **Local LLM**: No API calls to external providers.
*   **Local DB**: Your financial history stays on your disk.
*   **Secure Secrets**: Your passwords are managed via `.env`, which is explicitly ignored by Git.
*   **Ignored Data**: Your PDFs are explicitly ignored by Git via `.gitignore`.
