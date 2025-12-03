import sys
import os
import datetime
# Add the /app directory to the python path so we can import from 'app'
sys.path.append('/app')

try:
    from app.crypto_utils import get_totp_object
except ImportError:
    # Fallback for local testing if not running from root
    sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
    from app.crypto_utils import get_totp_object

SEED_FILE = "/data/seed.txt"

def log_cron_job():
    # 1. Check if seed exists
    if not os.path.exists(SEED_FILE):
        print(f"[{datetime.datetime.now(datetime.timezone.utc)}] Error: Seed file not found at {SEED_FILE}", file=sys.stderr)
        return

    try:
        # 2. Read the seed
        with open(SEED_FILE, "r") as f:
            hex_seed = f.read().strip()

        # 3. Generate the code
        totp = get_totp_object(hex_seed)
        code = totp.now()

        # 4. Format timestamp (Must be UTC)
        # Format: YYYY-MM-DD HH:MM:SS 2FA Code: XXXXXX
        now_utc = datetime.datetime.now(datetime.timezone.utc)
        timestamp = now_utc.strftime("%Y-%m-%d %H:%M:%S")
        
        # 5. Print to stdout (Cron will redirect this to the log file)
        print(f"{timestamp} 2FA Code: {code}")

    except Exception as e:
        print(f"Error in cron job: {e}", file=sys.stderr)

if __name__ == "__main__":
    log_cron_job()