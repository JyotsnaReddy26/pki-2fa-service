import requests
import json
import sys

# --- CONFIGURATION ---
STUDENT_ID = "23P31A4441" 
GITHUB_REPO_URL = "https://github.com/JyotsnaReddy26/pki-2fa-service" 
API_URL = "https://eajeyq4r3zljoq4rpovy2nthda0vtjqf.lambda-url.ap-south-1.on.aws"

def get_encrypted_seed():
    # 1. Read your public key
    try:
        with open("student_public.pem", "r") as f:
            public_key_content = f.read()
    except FileNotFoundError:
        print("Error: student_public.pem not found. Run generate_keys.py first.")
        return

    # 2. Prepare the payload [cite: 302]
    payload = {
        "student_id": "23A91A05F3",
        "github_repo_url": "https://github.com/Lova-Reddy/pki-2fa-service",
        "public_key": public_key_content
    }

    print(f"Requesting seed from Instructor API...")
    print(f"ID: {STUDENT_ID}")
    print(f"Repo: {GITHUB_REPO_URL}")

    # 3. Send POST request
    try:
        response = requests.post(API_URL, json=payload, timeout=10)
        
        if response.status_code != 200:
            print(f"Error: API returned status {response.status_code}")
            print(response.text)
            return

        data = response.json()
        
        # 4. Save the encrypted seed
        if "encrypted_seed" in data:
            seed_content = data["encrypted_seed"]
            # Save to encrypted_seed.txt [cite: 318]
            with open("encrypted_seed.txt", "w") as f:
                f.write(seed_content)
            print("\nSUCCESS! ----------------------")
            print("Received encrypted seed.")
            print("Saved to 'encrypted_seed.txt'")
            print("Do NOT commit this file to Git.")
        else:
            print("Error: Response missing 'encrypted_seed'")
            print(data)

    except Exception as e:
        print(f"Request failed: {e}")

if __name__ == "__main__":
    get_encrypted_seed()