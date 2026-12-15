
import os
from groq import Groq

def get_bot_response(prompt, model="llama-3.3-70b-versatile"):
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        return "Ralat: GROQ_API_KEY belum ditetapkan."

    try:
        client = Groq(api_key=api_key)

        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.7,
            max_tokens=2048
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"Ralat AI: {str(e)}"
      
