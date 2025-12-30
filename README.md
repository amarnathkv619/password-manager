# Python Password Manager

A secure command-line password manager built using Python.

## Features
- Master password authentication using SHA-256 hashing
- Secure password storage using Fernet symmetric encryption
- Persistent encryption key management
- Hidden password input using getpass
- Graceful handling of corrupted or invalid entries

## Security Design
- Master password is never stored; only its hash is saved
- Account passwords are encrypted before being written to disk
- Encryption key is generated once and reused securely
- Sensitive runtime files are excluded using .gitignore

## Technologies Used
- Python
- cryptography (Fernet)
- hashlib

## How to Run
```bash
pip install cryptography
python password_manager.py
