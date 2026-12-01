from fastapi import FastAPI, Request
import httpx
import os

app = FastAPI()

# Используем ProxyAPI (работает в РФ, дает бесплатные токены при регистрации)
API_URL = "https://api.proxyapi.ru/openai/v1/chat/completions"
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
                "model": "gpt-4o-mini",
                "messages": [{"role": "user", "content": user_text}],
            },
            timeout=30.0
        )
    
    try:
        # Пытаемся достать ответ
        answer = response.json()["choices"][0]["message"]["content"]
    except Exception as e:
        # Если произошла ошибка, выводим её в логи и просим Алису повторить
        print(f"Ошибка API: {response.text}")
        answer = "Извините, произошла ошибка при обращении к нейросети. Проверьте баланс и ключ."

    return {
        "version": body["version"],
        "session": body["session"],
        "response": {
            "end_session": False,
            "text": answer
        }
    }
