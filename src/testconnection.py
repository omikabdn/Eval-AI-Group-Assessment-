import os
import sys
 
import yaml
from dotenv import load_dotenv
from openai import OpenAI
 
load_dotenv()
cfg = yaml.safe_load(open("config.yaml", encoding="utf-8"))
key = os.environ.get("KRUTRIM_API_KEY")
if not key:
    sys.exit("No key found. Check that the file is named .env and contains KRUTRIM_API_KEY=...")
 
client = OpenAI(base_url=cfg["model"]["base_url"], api_key=key, max_retries=0, timeout=30)
try:
    r = client.chat.completions.create(
        model=cfg["model"]["name"],
        messages=[{"role": "user", "content": "Reply with the word OK."}],
        max_tokens=5,
    )
    print("SUCCESS:", r.choices[0].message.content)
except Exception as e:
    print("FAILED:", type(e).__name__, str(e)[:300])