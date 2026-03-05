import requests
import json

OLLAMA_API_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.1:8b"

def generate_insights(monthly_summary_text):
    """
    Given a monthly summary (e.g., income, expenses by category, top merchants),
    prompts the local Ollama LLM to generate financial insights and advice.
    """
    prompt = f"""You are an expert personal finance advisor. 
Based on the following monthly spending summary, provide:
1. Short spending insights (what stands out).
2. Overspending warnings (if any).
3. Budget improvement suggestions.
4. Saving recommendations.

Keep the output concise, structured with bullet points, and highly readable. Do not produce an introduction, just start with the insights.

Monthly Summary:
{monthly_summary_text}

Financial Insights Report:"""

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.7,
            "num_predict": 500
        }
    }

    try:
        response = requests.post(OLLAMA_API_URL, json=payload, timeout=60)
        response.raise_for_status()
        data = response.json()
        return data.get("response", "Could not generate insights at this time.")
    except Exception as e:
        print(f"Error generating insights: {e}")
        return "Insight generation failed due to a connection or processing error."
