import argparse
import base64
import getpass
import os
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

def derive_key(password, salt):
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
    )
    return base64.urlsafe_b64encode(kdf.derive(password.encode()))

def main():
    parser = argparse.ArgumentParser(description="Encrypt files with password protection.")
    parser.add_argument('--files', nargs='*', help='Specific files to encrypt (default: all eligible files)')
    parser.add_argument('--backup', action='store_true', help='Create backups before encrypting')
    args = parser.parse_args()

    # Get all files
    all_files = [f for f in os.listdir() if os.path.isfile(f)]
    excluded = {'main.py', 'decrypt.py', 'thekey.key', 'requirements.txt', 'README.txt'}
    to_encrypt = args.files if args.files else [f for f in all_files if f not in excluded]

    if not to_encrypt:
        print("No files to encrypt.")
        return

    print(f"Files to encrypt: {to_encrypt}")

    # Generate Fernet key
    key = Fernet.generate_key()

    # Prompt for password to protect the key
    password = getpass.getpass("Enter password to protect the key: ")
    salt = os.urandom(16)
    derived_key = derive_key(password, salt)

    # Encrypt the Fernet key with the derived key
    fernet_derived = Fernet(derived_key)
    encrypted_key = fernet_derived.encrypt(key)

    # Save salt and encrypted key
    with open('thekey.key', 'wb') as f:
        f.write(salt + encrypted_key)

    # Encrypt files
    for file in to_encrypt:
        try:
            if args.backup:
                os.rename(file, file + '.bak')
                with open(file + '.bak', 'rb') as f:
                    contents = f.read()
            else:
                with open(file, 'rb') as f:
                    contents = f.read()

            encrypted = Fernet(key).encrypt(contents)
            with open(file, 'wb') as f:
                f.write(encrypted)
        except Exception as e:
            print(f"Error encrypting {file}: {e}")

    print("Encryption successful!")

if __name__ == "__main__":
    main()
