#!/usr/bin/env python3

"""
A script to decrypt the token received from the /t endpoint.

Usage:
  python3 decrypt.py <encrypted_token_hex> <t_fingerprint>

Example:
  python3 decrypt.py "your_encrypted_hex_string_here" "your_t_fingerprint_here"
"""

import sys
import hashlib
from datetime import datetime, timezone
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

def decrypt_token(encrypted_token_hex: str, t_fingerprint: str, verbose: bool = False) -> str:
    """
    Decrypts the Vault token using the provided fingerprint and the current hour's timestamp.
    """
    if verbose:
      print("--- Starting Decryption ---")

    # --- 1. Derive the PBKDF2 Key ---
    
    # 1.1. Calculate the password for PBKDF2 (SHA256 of the T-FINGERPRINT)
    pbkdf2_password = hashlib.sha256(t_fingerprint.encode('utf-8')).hexdigest().encode('utf-8')
    if verbose:
      print(f"PBKDF2 Password (SHA256 of fingerprint): {pbkdf2_password.decode()}")

    # 1.2. Generate the salt (UTC timestamp of the current hour)
    now_utc = datetime.now(timezone.utc)
    salt_time = now_utc.replace(minute=0, second=0, microsecond=0)
    salt = str(salt_time.timestamp()).encode('utf-8')
    if verbose:
      print(f"PBKDF2 Salt (Timestamp of current hour): {salt.decode()} ({salt_time})")

    # 1.3. Generate the 32-byte (256-bit) key using PBKDF2 with 10 iterations
    decryption_key = PBKDF2(pbkdf2_password, salt, dkLen=32, count=10)
    if verbose:
      print(f"Derived Decryption Key (Hex): {decryption_key.hex()}")

    # --- 2. Decrypt the Token ---

    # 2.1. Convert the encrypted hex token into raw bytes
    encrypted_token_bytes = bytes.fromhex(encrypted_token_hex)

    # 2.2. Use AES-256-ECB to decrypt
    cipher = AES.new(decryption_key, AES.MODE_ECB)
    decrypted_padded_token = cipher.decrypt(encrypted_token_bytes)

    # 2.3. Remove PKCS7 padding
    decrypted_token = unpad(decrypted_padded_token, AES.block_size)

    if verbose:
      print("--- Decryption Complete. Result bellow ---")
    return decrypted_token.decode('utf-8')

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)

    encrypted_hex = sys.argv[1]
    fingerprint = sys.argv[2]

    try:
        decrypted_result = decrypt_token(encrypted_hex, fingerprint)
        print(f"{decrypted_result}")
    except Exception as e:
        print(f"\nAn error occurred during decryption: {e}")
        print("Please ensure the token and fingerprint are correct, and that you are running this within the same hour the token was generated.")
        sys.exit(1)