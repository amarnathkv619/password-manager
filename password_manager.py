import os
import hashlib
from cryptography.fernet import Fernet
from cryptography.fernet import InvalidToken
import getpass



# -------------------KEY MANAGEMENT-----------------------------

# This function ensures that the encryption key is persistent.
# If we generate a new key every time, previously stored passwords
# would become impossible to decrypt.
def load_key():
    if os.path.exists("key.key"):
        # Key already exists → reuse it
        with open("key.key", "rb") as key_file:
            return key_file.read()
    else:
        # First run → generate and store a new key
        key = Fernet.generate_key()
        with open("key.key", "wb") as key_file:
            key_file.write(key)
        return key


# Load the key once and create a Fernet object.
# This single object is reused for both encryption and decryption.
key = load_key()
fer = Fernet(key)


# ------------------MASTER PASSWORD HANDLING--------------------------

# This function runs only on the first execution of the program.
# The master password is hashed (not encrypted) because we never
# need to retrieve it — only verify it later.
def set_master_password():
    master_pwd = getpass.getpass("Set a master password: ")

    # Hashing makes the password irreversible.
    # Even if the file is stolen, the original password cannot be recovered.
    master_hash = hashlib.sha256(master_pwd.encode()).hexdigest()

    with open("master.txt", "w") as f:
        f.write(master_hash)


# This function verifies the master password on every subsequent run.
# If the hash does not match, the program exits immediately.
def verify_master_password():
    master_pwd = getpass.getpass("Enter the master password: ")
    master_hash = hashlib.sha256(master_pwd.encode()).hexdigest()

    with open("master.txt", "r") as f:
        stored_hash = f.read()

    # Authentication check
    if master_hash != stored_hash:
        print("Incorrect master password")
        quit()


# ------------PASSWORD STORAGE OPERATIONS-------------------


# Adds a new account and password.
# The password is encrypted before being written to the file.
def add():
    name = input("Account name: ")
    pwd = getpass.getpass("Password: ")

    # Convert password to bytes → encrypt → convert back to string
    pwd_bytes = pwd.encode()
    encrypted_pwd = fer.encrypt(pwd_bytes)
    encrypted_pwd_str = encrypted_pwd.decode()

    # Account name is stored in plain text for readability,
    # password remains encrypted.
    with open("password.txt", "a") as f:
        f.write(name + "|" + encrypted_pwd_str + "\n")


# Displays stored accounts and decrypts passwords at runtime.
# Decryption only works if the correct key is present.
def view():
    with open("password.txt", "r") as f:
        for line in f:
            data = line.rstrip()
            name, encrypted_pwd = data.split("|")

            try:
                encrypted_pwd_bytes = encrypted_pwd.encode()
                decrypted_pwd = fer.decrypt(encrypted_pwd_bytes)
                decrypted_pwd_str = decrypted_pwd.decode()
                print(f"Account: {name} | Password: {decrypted_pwd_str}")

            except InvalidToken:
                print(f"Skipped corrupted entry for account: {name}")


# ------------MAIN APPLICATION FLOW------------------


def main():
    # First-run check:
    # If no master password exists, force the user to create one.
    # Otherwise, require authentication before proceeding.
    if not os.path.exists("master.txt"):
        set_master_password()
    else:
        verify_master_password()

   
    while True:
        mode = input("Would you like to add, view, or quit? ").lower()

        if mode == "quit":
            quit()
        elif mode == "add":
            add()
        elif mode == "view":
            view()
        else:
            print("Invalid mode")



if __name__ == "__main__":
    main()
