import os
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()
# ... rest of the file ...

# Load variables from .env file for local development
load_dotenv()

url: str = os.environ.get("SUPABASE_URL")
key: str = os.environ.get("SUPABASE_SERVICE_ROLE_KEY")

if not url or not key:
    raise ValueError("Missing SUPABASE_URL or SUPABASE_SERVICE_ROLE_KEY in environment variables")

# Initialize Supabase client
# Note: We use the service_role key here because this is a secure backend environment
supabase: Client = create_client(url, key)
