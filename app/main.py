from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel
import os
import time
# Import the logic we just wrote
from app.crypto_utils import decrypt_seed_data, get_totp_object

app = FastAPI()

# --- CONFIGURATION ---
# We use 'data/seed.txt' for local testing. 
# In Docker, we will map a volume here so it survives restarts.
SEED_FILE_PATH = "/data/seed.txt"
PRIVATE_KEY_PATH = "student_private.pem"


class DecryptRequest(BaseModel):
    encrypted_seed: str

class VerifyRequest(BaseModel):
    code: str

@app.post("/decrypt-seed")
def decrypt_seed_endpoint(request: DecryptRequest):
    try:
        # 1. Decrypt the seed
        decrypted_seed = decrypt_seed_data(request.encrypted_seed, PRIVATE_KEY_PATH)
        
        # 2. Save to persistent storage
        # We write to the 'data' folder
        os.makedirs(os.path.dirname(SEED_FILE_PATH), exist_ok=True)
        with open(SEED_FILE_PATH, "w") as f:
            f.write(decrypted_seed)
            
        return {"status": "ok"}
    except Exception as e:
        # Requirement: Return HTTP 500 on failure
        raise HTTPException(status_code=500, detail="Decryption failed")

@app.get("/generate-2fa")
def generate_2fa_endpoint():
    # 1. Check if seed exists
    if not os.path.exists(SEED_FILE_PATH):
        raise HTTPException(status_code=500, detail="Seed not decrypted yet")
    
    # 2. Read seed
    with open(SEED_FILE_PATH, "r") as f:
        hex_seed = f.read().strip()
        
    # 3. Generate Code
    totp = get_totp_object(hex_seed)
    code = totp.now()
    
    # 4. Calculate remaining validity
    # (30 - (current_time % 30))
    time_remaining = totp.interval - (int(time.time()) % totp.interval)
    
    return {"code": code, "valid_for": time_remaining}

@app.post("/verify-2fa")
def verify_2fa_endpoint(request: VerifyRequest):
    if not os.path.exists(SEED_FILE_PATH):
        raise HTTPException(status_code=500, detail="Seed not decrypted yet")
        
    with open(SEED_FILE_PATH, "r") as f:
        hex_seed = f.read().strip()
        
    totp = get_totp_object(hex_seed)
    
    # Verify with tolerance of 1 period (+/- 30 seconds)
    is_valid = totp.verify(request.code, valid_window=1)
    
    return {"valid": is_valid}