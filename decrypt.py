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
    parser = argparse.ArgumentParser(description="Decrypt files with password protection.")
    parser.add_argument('--files', nargs='*', help='Specific files to decrypt (default: all eligible files)')
    args = parser.parse_args()

    if not os.path.exists('thekey.key'):
        print("Key file not found. Cannot decrypt.")
        return

    # Get all files
    all_files = [f for f in os.listdir() if os.path.isfile(f)]
    excluded = {'main.py', 'decrypt.py', 'thekey.key', 'requirements.txt', 'README.txt'}
    to_decrypt = args.files if args.files else [f for f in all_files if f not in excluded]

    if not to_decrypt:
        print("No files to decrypt.")
        return

    print(f"Files to decrypt: {to_decrypt}")

    # Prompt for password
    password = getpass.getpass("Enter password to unlock the key: ")

    # Read salt and encrypted key
    with open('thekey.key', 'rb') as f:
        data = f.read()
    salt = data[:16]
    encrypted_key = data[16:]

    # Derive key and decrypt the Fernet key
    derived_key = derive_key(password, salt)
    fernet_derived = Fernet(derived_key)
    try:
        key = fernet_derived.decrypt(encrypted_key)
    except Exception as e:
        print(f"Invalid password or corrupted key: {e}")
        return

    # Decrypt files
    for file in to_decrypt:
        try:
            with open(file, 'rb') as f:
                contents = f.read()
            decrypted = Fernet(key).decrypt(contents)
            with open(file, 'wb') as f:
                f.write(decrypted)
        except Exception as e:
            print(f"Error decrypting {file}: {e}")

    print("Decryption successful!")

if __name__ == "__main__":
    main()
