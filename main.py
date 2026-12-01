from fastapi import FastAPI, Request
import httpx
import os

app = FastAPI()

# Правильный URL для ProxyAPI
API_URL = "https://api.proxyapi.ru/v1/chat/completions"
API_KEY = os.getenv("DEEPSEEK_API_KEY") 

@app.post("/")
async def main(request: Request):
    body = await request.json()
    user_text = body["request"]["original_utterance"]

    async with httpx.AsyncClient() as client:
        response = await client.post(
            API_URL,
            headers={"Authorization": f"Bearer {API_KEY}"},
            json={
                "model": "openai/gpt-4o-mini",
                "messages": [{"role": "user", "content": user_text}],
            },
            timeout=30.0
        )
    
    if response.status_code == 200:
        answer = response.json()["choices"][0]["message"]["content"]
    else:
        # Выводим реальную ошибку в логи FastAPI Cloud
        print(f"Ошибка API (код {response.status_code}): {response.text}")
        answer = f"Ошибка API: код {response.status_code}. Проверьте ключ и баланс."

    return {
        "version": body["version"],
        "session": body["session"],
        "response": {
            "end_session": False,
            "text": answer
        }
    }
