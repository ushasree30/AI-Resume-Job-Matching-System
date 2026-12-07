
import os
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_KEY")

print("URL found:", bool(url))
print("Publishable key found:", bool(key))
print("URL format looks correct:", bool(url and url.startswith("https://") and ".supabase.co" in url))
print("Key format looks correct:", bool(key and key.startswith("sb_publishable_")))

try:
    client = create_client(url, key)
    print("\nSUCCESS: Supabase client initialized!")
except Exception as error:
    print("\nERROR TYPE:", type(error).__name__)
    print("ERROR MESSAGE:", str(error))
