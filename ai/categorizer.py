import requests
import json

OLLAMA_API_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.1:8b"

CATEGORIES = [
    "food",
    "transport",
    "shopping",
    "groceries",
    "subscriptions",
    "rent",
    "utilities",
    "salary",
    "transfer",
    "daily spending",
    "other"
]

def categorize_transaction(description):
    """
    Prompts the Ollama local LLM to return exactly one category 
    for the given transaction description.
    """
    prompt = f"""You are a personal finance assistant. 
Categorize the following bank transaction description into exactly one of these categories:
{', '.join(CATEGORIES)}.

Respond with ONLY the category word, nothing else. No punctuation, no explanation.

Transaction Description: {description}
Category:"""

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.0, # Deterministic answer
            "num_predict": 10
        }
    }

    try:
        response = requests.post(OLLAMA_API_URL, json=payload, timeout=15)
        response.raise_for_status()
        data = response.json()
        category = data.get("response", "").strip().lower()
        
        # Verify the returned category is valid
        if category in CATEGORIES:
            return category
        
        # Fallback 1: Check if any category string is in the response (LLM sometimes ignores rules)
        for c in CATEGORIES:
            if c in category:
                return c
                
        return "other"
    except Exception as e:
        print(f"Error classifying '{description}': {e}")
        return "other"

def batch_categorize(transactions_df):
    """
    Creates a new column 'category' based on LLM suggestions if not present.
    In a real scenario, this would apply 'categorize_transaction' to each row.
    """
    if transactions_df.empty:
        return transactions_df
        
    categories = []
    print(f"Categorizing {len(transactions_df)} transactions using Ollama...")
    for idx, row in transactions_df.iterrows():
        cat = categorize_transaction(row['description'])
        categories.append(cat)
        
    transactions_df['category'] = categories
    return transactions_df
