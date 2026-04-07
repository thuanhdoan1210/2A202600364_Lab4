import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

BASE_URL = "https://mkp-api.fptcloud.com"
API_KEY = os.getenv("FPT_API_KEY", "your-api-key")  # Thay "your-api-key" bằng khóa API thực của bạn
MODEL_NAME = "gpt-oss-20b"

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

response = client.chat.completions.create(
    model=MODEL_NAME,
    messages=[{"role": "user", "content": "Xin chào?"}]
)

print(response.choices[0].message.content)