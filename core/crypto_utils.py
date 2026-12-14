"""
Cryptographic Utilities
Handles encryption, decryption, and hashing
"""

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.backends import default_backend
import hashlib
import os


def generate_aes_key():
    """Generate a random AES key (Fernet format)"""
    return Fernet.generate_key()


def encrypt_file(file_path, aes_key):
    """Encrypt file using AES (Fernet)"""
    
    # Read file content
    with open(file_path, 'rb') as f:
        file_data = f.read()
    
    # Create Fernet cipher
    cipher = Fernet(aes_key)
    
    # Encrypt data
    encrypted_data = cipher.encrypt(file_data)
    
    # Save encrypted file
    encrypted_path = file_path + '.encrypted'
    with open(encrypted_path, 'wb') as f:
        f.write(encrypted_data)
    
    print(f"[+] File encrypted: {encrypted_path}")
    return encrypted_data


def decrypt_file(encrypted_data, aes_key, output_path):
    """Decrypt file using AES (Fernet)"""
    
    # Create Fernet cipher
    cipher = Fernet(aes_key)
    
    # Decrypt data
    decrypted_data = cipher.decrypt(encrypted_data)
    
    # Save decrypted file
    with open(output_path, 'wb') as f:
        f.write(decrypted_data)
    
    print(f"[+] File decrypted: {output_path}")
    return decrypted_data


def encrypt_aes_key(aes_key, public_key):
    """Encrypt AES key using RSA public key"""
    
    encrypted_key = public_key.encrypt(
        aes_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    
    print("[+] AES Key encrypted with RSA")
    return encrypted_key


def decrypt_aes_key(encrypted_key, private_key):
    """Decrypt AES key using RSA private key"""
    
    decrypted_key = private_key.decrypt(
        encrypted_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    
    print("[+] AES Key decrypted with RSA")
    return decrypted_key


def calculate_hash(file_path):
    """Calculate SHA-256 hash of a file"""
    
    sha256 = hashlib.sha256()
    
    with open(file_path, 'rb') as f:
        while chunk := f.read(4096):
            sha256.update(chunk)
    
    file_hash = sha256.hexdigest()
    print(f"[+] SHA-256 Hash: {file_hash}")
    return file_hash


def verify_hash(file_path, expected_hash):
    """Verify file integrity using hash"""
    
    actual_hash = calculate_hash(file_path)
    
    if actual_hash == expected_hash:
        print("[+] Integrity Verified: File is intact!")
        return True
    else:
        print("[-] Integrity Failed: File was tampered!")
        return False