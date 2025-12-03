from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization

def generate_rsa_keypair():
    print("Generating 4096-bit RSA keys... (this may take a moment)")
    
    # 1. Generate the private key
    # We use 65537 as the public exponent (standard) and 4096 bits for size 
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=4096,
    )

    # 2. Save Private Key (The Unlocker)
    # stored as 'student_private.pem' [cite: 278]
    with open("student_private.pem", "wb") as f:
        f.write(private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        ))

    # 3. Save Public Key (The Lock)
    # stored as 'student_public.pem' [cite: 279]
    public_key = private_key.public_key()
    with open("student_public.pem", "wb") as f:
        f.write(public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ))

    print("Success! Keys saved: student_private.pem and student_public.pem")

if __name__ == "__main__":
    generate_rsa_keypair()