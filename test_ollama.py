
import requests


url = "http://localhost:11434/api/chat"

data = {

    "model": "llama3.2:1b",

    "messages": [
        {
            "role": "user",
            "content": "What is an invoice? Explain simply."
        }
    ],

    "stream": False
}


try:

    response = requests.post(
        url,
        json=data,
        timeout=120
    )

    response.raise_for_status()

    result = response.json()

    print("Llama Response:")
    print(result["message"]["content"])


except requests.exceptions.RequestException as error:

    print("Could not connect to Ollama:", error)