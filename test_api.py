import os
from dotenv import load_dotenv
load_dotenv()

API_KEY = os.getenv("WEATHER_API_KEY")

print("API key loaded:", bool(API_KEY))
print("API key length:", len(API_KEY) if API_KEY else 0)