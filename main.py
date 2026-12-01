from fastapi import FastAPI, Request
import httpx
import os

app = FastAPI()

# Настройки для YandexGPT
YANDEX_API_URL = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"
YANDEX_API_KEY = os.getenv("YANDEX_API_KEY")
YANDEX_FOLDER_ID = os.getenv("YANDEX_FOLDER_ID")

@app.post("/")
async def main(request: Request):
    body = await request.json()
    user_text = body["request"]["original_utterance"]

    headers = {
        "Authorization": f"Api-Key {YANDEX_API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "modelUri": f"gpt://{YANDEX_FOLDER_ID}/yandexgpt-lite/latest",
        "completionOptions": {
            "stream": False,
            "temperature": 0.6,
            "maxTokens": 2000
        },
        "messages": [
            {"role": "user", "text": user_text}
        ]
    }

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                YANDEX_API_URL,
                headers=headers,
                json=payload,
                timeout=30.0
            )
            response.raise_for_status()
            answer = response.json()["result"]["alternatives"][0]["message"]["text"]
        except Exception as e:
            print(f"Ошибка YandexGPT: {e}")
            if 'response' in locals():
                print(f"Ответ сервера: {response.text}")
            answer = "Извините, произошла ошибка при обращении к нейросети."

    return {
        "version": body["version"],
        "session": body["session"],
        "response": {
            "end_session": False,
            "text": answer
        }
    }
