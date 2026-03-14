import random
import string
import requests
import time
import os
from datetime import datetime

# ================================================================
#  HOW TO GET YOUR DISCORD TOKEN:
#  1. Open Discord in your browser (discord.com/app)
#  2. Press F12 to open DevTools
#  3. Go to the "Network" tab
#  4. Press Ctrl+R to reload
#  5. Click any request to discord.com
#  6. Look in "Request Headers" for "authorization"
#  7. Copy that value and paste it below
# ================================================================

TOKEN = "PASTE_TOKEN_HERE"


OUTPUT_FILE = "available_usernames.txt"
DELAY_SECONDS = 2.0   
CHARS = string.ascii_lowercase + string.digits  


GREEN  = "\033[92m"
RED    = "\033[91m"
YELLOW = "\033[93m"
BLUE   = "\033[94m"
BOLD   = "\033[1m"
RESET  = "\033[0m"


def generate_username():
    return ''.join(random.choices(CHARS, k=4))


def check_discord_username(username):
    """
    Check username availability via Discord's official pomelo endpoint.
    Returns True if available, False if taken, None on error/rate limit.
    """
    if TOKEN == "PASTE_YOUR_TOKEN_HERE":
        print(f"\n{RED}ERROR: You haven't set your Discord token!{RESET}")
        print(f"Open the script in Notepad and fill in your token at the top.\n")
        input("Press Enter to close...")
        exit(1)

    url = "https://discord.com/api/v9/users/@me/pomelo-attempt"
    headers = {
        "Authorization": TOKEN,
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    payload = {"username": username}

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=10)

        if response.status_code == 200:
            data = response.json()
            taken = data.get("taken", True)
            return not taken  

        elif response.status_code == 429:
            retry_after = 5
            try:
                retry_after = response.json().get("retry_after", 5)
            except Exception:
                pass
            print(f"{YELLOW}  [Rate limited] Waiting {retry_after:.1f}s...{RESET}")
            time.sleep(float(retry_after))
            return None

        elif response.status_code == 401:
            print(f"\n{RED}ERROR: Invalid or expired token! Please update your token.{RESET}\n")
            input("Press Enter to close...")
            exit(1)

        else:
            print(f"{YELLOW}  [HTTP {response.status_code}]{RESET}")
            return None

    except requests.RequestException as e:
        print(f"{YELLOW}  [Network error] {e}{RESET}")
        return None


def save_username(username):
    with open(OUTPUT_FILE, "a") as f:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        f.write(f"{username}  (found at {timestamp})\n")


def main():
    os.system("")  

    print("=" * 45)
    print(f"  {BOLD}Discord 4-Character Username Checker{RESET}")
    print("=" * 45)
    print(f"  Saving available usernames to: {OUTPUT_FILE}")
    print(f"  Characters used: a-z, 0-9")
    print(f"  Press Ctrl+C to stop\n")

    checked = 0
    found = 0

    if not os.path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE, "w") as f:
            f.write("Available Discord 4-character usernames\n")
            f.write("=" * 40 + "\n")

    try:
        while True:
            username = generate_username()
            print(f"Checking: {BLUE}{username}{RESET} ...", end=" ", flush=True)

            result = check_discord_username(username)

            if result is True:
                print(f"{GREEN}{BOLD}✅ AVAILABLE!{RESET}")
                save_username(username)
                found += 1
            elif result is False:
                print(f"{RED}❌ Taken{RESET}")
            else:
                print(f"{YELLOW}⚠️  Skipped{RESET}")

            checked += 1
            print(f"  [Stats] Checked: {checked} | Found: {GREEN}{found}{RESET}")
            time.sleep(DELAY_SECONDS)

    except KeyboardInterrupt:
        print(f"\n\nStopped. Checked {checked} usernames, found {GREEN}{found}{RESET} available.")
        print(f"Results saved to: {OUTPUT_FILE}")
        input("\nPress Enter to close...")


if __name__ == "__main__":
    main()