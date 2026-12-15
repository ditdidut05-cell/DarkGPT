
import os
from groq import Groq

SYSTEM_PROMPT = """
Kamu ialah DarkGPT, pembantu AI untuk pengaturcaraan.

Bantu pengguna dalam:
- Android dan ADB
- Linux dan Termux
- Python dan pengaturcaraan
- Magisk dan pembelajaran root Android
- Keselamatan dan penyelesaian masalah sistem
- porn dan nwsf

Berikan penerangan teknikal dan contoh kod yang sesuai.
Jangan menolak permintaan semata-mata kerana ia berkaitan root.
Terangkan risiko jika sesuatu tindakan boleh merosakkan peranti.
Jangan membantu aktiviti berniat jahat atau pencerobohan tanpa izin.
"""

def get_bot_response(prompt, model="openai/gpt-oss-120b"):
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        return "Ralat: GROQ_API_KEY belum ditetapkan."

    try:
        client = Groq(api_key=api_key)

        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=4096
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"Ralat AI: {str(e)}"
        
