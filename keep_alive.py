"""
Supabase keep-alive script.
Prevents free tier project from pausing due to inactivity.
Run manually or via GitHub Actions cron (every 5 days).
"""

import os
from datetime import datetime
from supabase import create_client

url = os.environ.get("SUPABASE_URL", "")
key = os.environ.get("SUPABASE_KEY", "")

if not url or not key:
    print("ERROR: SUPABASE_URL and SUPABASE_KEY must be set")
    exit(1)

client = create_client(url, key)
result = client.table('posts').select('id', count='exact').limit(1).execute()
count = result.count if hasattr(result, 'count') else len(result.data)

print(f"Supabase is alive! Posts: {count} | Time: {datetime.now().isoformat()}")
