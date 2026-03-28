import os
import requests
from dotenv import load_dotenv

# Load the API key from your .env file
load_dotenv()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

def get_dsa_score(text):
    """
    Checks if the input is related to your specified DSA topics.
    """
    dsa_topics = {
        "array", "linked list", "stack", "queue", "tree", "graph", "heap", "hash",
        "binary search", "sorting", "recursion", "dynamic programming", "dp",
        "greedy", "backtracking", "bit manipulation", "complexity", "big o",
        "time complexity", "space complexity", "dijkstra", "bfs", "dfs", "trie",
        "pointer", "sorting", "merge sort", "quick sort", "avl", "segment tree"
    }
    
    # Check if any topic keyword exists in the lowercased input string
    return any(topic in text.lower() for topic in dsa_topics)

def get_response(user_input, history):
    """
    Handles conversation logic using GPT-3.5 Turbo.
    """
    if not OPENROUTER_API_KEY:
        return "**Missing API Key:** Ensure `OPENROUTER_API_KEY` is set in your `.env` file."

    # 1. Topic Filtering (The 'Rude' Instructor Logic)
    if not get_dsa_score(user_input):
        return (
            "###  Access Denied\n"
            "Listen, I am a **DSA_Instructor**. I don't have the memory bandwidth for "
            "non-algorithmic chatter. Ask me about a Data Structure or an Algorithm, or terminate this session."
        )

    # 2. API Call for DSA Questions
    try:
        # Prepare System Message
        messages = [
            {
                "role": "system", 
                "content": (
                    "You are a professional, elite DSA Instructor. "
                    "Explain concepts using First Principles. Use Bold text for key terms. "
                    "Always provide a clean code implementation and a Time/Space complexity table."
                )
            }
        ]
        
        # 3. Add History Context
        # This assumes history is a list of tuples: [("You", "msg"), ("Bot", "msg")]
        for sender, msg in history:
            role = "user" if sender == "You" else "assistant"
            messages.append({"role": role, "content": msg})
            
        # Add the current user question
        messages.append({"role": "user", "content": user_input})

        # 4. Request to OpenRouter
        response = requests.post(
            url="https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "Content-Type": "application/json",
                "HTTP-Referer": "http://localhost:8501", # Required by OpenRouter
                "X-Title": "DSA Instructor v1"
            },
            json={
                "model": "openai/gpt-3.5-turbo", 
                "messages": messages,
                "temperature": 0.7 # Balanced creativity and accuracy
            }
        )
        
        if response.status_code == 200:
            return response.json()['choices'][0]['message']['content']
        else:
            return f" **OpenRouter Error:** {response.status_code} - {response.json().get('error', {}).get('message', 'Unknown Error')}"

    except Exception as e:
        return f" **Critical System Error:** {str(e)}"

def generate_practice(topic):
    """
    Sidebar feature to generate a quick challenge.
    """
    return f"**Challenge:** Explain and implement a {topic} in Python. Then, calculate the Big O complexity for its most common operations."