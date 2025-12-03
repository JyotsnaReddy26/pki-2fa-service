import base64
import pyotp
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding

def decrypt_seed_data(encrypted_seed_b64: str, private_key_path: str) -> str:
    """
    Decrypts the base64 encrypted seed using the private key.
    Strict Requirements: RSA-OAEP, SHA-256, MGF1.
    """
    try:
        # 1. Load the Private Key
        with open(private_key_path, "rb") as key_file:
            private_key = serialization.load_pem_private_key(
                key_file.read(),
                password=None
            )

        # 2. Decode Base64 to get raw bytes
        encrypted_bytes = base64.b64decode(encrypted_seed_b64)

        # 3. Decrypt using specific parameters from instructions
        # Padding: OAEP (Optimal Asymmetric Encryption Padding)
        # MGF: MGF1 with SHA-256
        # Hash: SHA-256
        decrypted_bytes = private_key.decrypt(
            encrypted_bytes,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )

        # 4. Decode to string and validate
        decrypted_seed = decrypted_bytes.decode('utf-8').strip()
        
        # Validation: Must be a 64-character hex string
        if len(decrypted_seed) != 64:
            raise ValueError(f"Invalid seed length: {len(decrypted_seed)}")
            
        return decrypted_seed
        
    except Exception as e:
        print(f"Decryption Error: {str(e)}")
        raise e

def get_totp_object(hex_seed: str):
    """
    Helper to create a TOTP object.
    CRITICAL: Convert Hex Seed -> Bytes -> Base32 before using pyotp.
    """
    # 1. Convert hex string (e.g., "a1b2...") to raw bytes
    seed_bytes = bytes.fromhex(hex_seed)
    
    # 2. Convert bytes to Base32 (Required by TOTP standard)
    base32_seed = base64.b32encode(seed_bytes).decode('utf-8')
    
    # 3. Create TOTP object (Defaults: SHA1, 30s interval, 6 digits)
    return pyotp.TOTP(base32_seed)