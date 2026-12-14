# ZeroTrace — Secure File Transfer System

**FS Cipher Core** — Version 1.0.0

ZeroTrace is a Python desktop application with a `CustomTkinter` GUI designed for secure file transfer using hybrid encryption (**RSA-2048** + **AES-128 via Fernet**) and file integrity verification (**SHA-256**).

## Team Members
* **Sumaira Majeed** (`CSEC231102071`)
* **Faizan Ahmad Faiz** (`CSEC231102110`)

## Key Features
* **Hybrid Encryption:** Protects file transfers using RSA-2048 key wrapping and AES-128 (Fernet) symmetric encryption.
* **Integrity Verification:** Computes SHA-256 hashes before sending and verifies them after decryption to detect tampering or corruption.
* **Multi-Tab Desktop GUI:** Includes **Send File**, **Receive File**, and **Key Manager** tabs with a splash screen and status logging.
* **Transfer Control:** Supports connection pre-checks, progress tracking, and mid-transfer cancellation without saving incomplete files on the receiver side.
* **LAN & Cross-Network Support:** Works over local networks using IP addresses and across separate networks using **ZeroTier** virtual IPs.

## Project Structure
* `main.py` — Application entry point that launches the splash screen and main window.
* `core/crypto_utils.py` — Encryption, decryption, and SHA-256 hash verification helpers.
* `core/key_generation.py` — Generates RSA-2048 public and private key pairs in `.pem` format.
* `core/network_utils.py` — TCP socket transfer, framing, chunked sending/receiving, and cancellation logic.
* `gui/main_app.py` — Main window and tab layout.
* `gui/splash_screen.py` — Startup splash screen.
* `gui/sender_tab.py` — Sender workflow UI and transfer controls.
* `gui/receiver_tab.py` — Receiver listener UI, decryption, and hash check output.
* `gui/key_manager.py` — Key generation, import, export, and management interface.
* `logo.jpg` — Project branding logo.
* `Network_Guide.txt` — Guide for transferring files across networks with ZeroTier.
* `Readme.txt` — Usage notes and license information.
* `version.txt` — Version details.
* `ZeroTrace Project Documentation.pdf` — Detailed project documentation and test summary.

## Tech Stack
* **Language:** Python 3
* **GUI:** CustomTkinter
* **Cryptography & Hashing:** RSA-2048, AES-128 (Fernet), SHA-256
* **Networking:** TCP Sockets (default port `5000`), ZeroTier (for cross-network setups)
