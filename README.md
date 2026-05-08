# 🛡 Sovereign Guard

**Secure System for User Data and Social Posts**  
CSE447 — Cryptography and Cryptanalysis | Spring 2026

---

## Overview

Sovereign Guard is a full-stack secure social platform built with **Python + Flask + SQLite**.  
All cryptographic algorithms are implemented **entirely from scratch** — no built-in encryption functions or crypto libraries are used, as required by the CSE447 lab specification.

---

## Cryptographic Algorithms

Exactly **3 algorithms** are used, each matching the corresponding lab notebook:

| Algorithm | Lab Notebook | Used For |
|---|---|---|
| **RSA-2048** | `CE447_Lab_5_RSA.ipynb` | Profile field encryption (username, email, phone) |
| **ECC P-256 (ECIES)** | `CSE447_Lab_7_ECC.ipynb` | Post content encryption |
| **SHA-256** | `CSE447_Lab_6_Hashing.ipynb` | Password hashing, 2FA PIN, MAC integrity, session tokens |

---

## Project Structure

```
sovereign_guard/
├── app.py                  # Flask application & all routes
├── models.py               # SQLite schema & database helpers
├── key_manager.py          # Key generation, wrapping, rotation
├── requirements.txt        # Only Flask is needed (no crypto libs)
├── crypto/
│   ├── __init__.py
│   ├── sha256.py           # SHA-256 from scratch (FIPS 180-4)
│   ├── hmac_impl.py        # SHA-256 MAC (data integrity)
│   ├── hash_password.py    # SHA-256 + salt password hashing (Lab 6)
│   ├── rsa.py              # RSA-2048 OAEP from scratch (Lab 5)
│   ├── ecc.py              # ECC P-256 ECIES from scratch (Lab 7)
│   └── totp.py             # SHA-256 PIN-based 2FA
├── templates/
│   ├── base.html
│   ├── index.html          # Landing page
│   ├── register.html       # User registration
│   ├── login.html          # Login
│   ├── setup_2fa.html      # 2FA PIN setup
│   ├── verify_2fa.html     # 2FA PIN entry
│   ├── feed.html           # Post feed
│   ├── post_new.html       # Create post
│   ├── post_edit.html      # Edit post
│   ├── profile.html        # View profile
│   ├── profile_edit.html   # Edit profile
│   ├── error.html          # 403/404 error page
│   └── admin/
│       ├── users.html      # Admin: user management
│       ├── keys.html       # Admin: key management & rotation
│       └── logs.html       # Admin: audit log
└── static/
    ├── style.css           # Dark-mode UI
    └── app.js              # Frontend interactions
```

---

## ⚙️ How to Run

### Prerequisites

- Python 3.8 or higher
- pip

### Step 1 — Clone the repository

```bash
git clone https://github.com/zhnverse/CSE447-SecureGuard.git
cd CSE447-SecureGuard
```

### Step 2 — Install dependencies

```bash
pip install flask
```

> No other packages are required. All cryptographic code is implemented from scratch.

### Step 3 — (Optional) Set environment variables

```bash
export SG_FLASK_SECRET="your-flask-secret-key"
export SG_MASTER_SECRET="your-master-key-for-key-wrapping"
```

> If skipped, default development secrets are used automatically.

### Step 4 — Run the application

```bash
python3 app.py
```

### Step 5 — Open in your browser

```
http://localhost:5000
```

---

## 🚀 First-Time Usage Guide

1. **Register an account**
   - Go to `http://localhost:5000/register`
   - Fill in username, email, phone, and password
   - ⚠️ The **first** registered account is automatically assigned the **Admin** role

2. **Set your 2FA PIN**
   - After registration you will be redirected to the 2FA setup page
   - Enter and confirm a **6-digit PIN** — this is your second factor
   - This PIN is stored as a SHA-256 hash (never in plaintext)

3. **Log in**
   - Enter your username and password
   - Enter your 6-digit 2FA PIN when prompted
   - You will be redirected to the secure feed

4. **Create posts**
   - Click **New Post** on the feed page
   - Title and content are automatically **encrypted with ECC** before being saved

5. **View your profile**
   - Your profile fields are **encrypted with RSA** in the database
   - They are decrypted on-the-fly when you view your profile

---

## 🔐 Security Features

### 1. Asymmetric Encryption (RSA-2048)
- Every user gets a unique 2048-bit RSA key pair at registration
- Profile fields (username, email, phone) are encrypted with the public key
- The private key is XOR-masked with a wrapping key derived from `SHA-256(master_secret + password_hash)` and stored encrypted in the database

### 2. Asymmetric Encryption (ECC P-256 via ECIES)
- Every user gets a unique ECC key pair at registration
- Posts are encrypted using Ephemeral ECDH + XOR stream cipher keyed by `SHA-256(shared_secret)`
- Implemented using the Lab 7 `point_add` (unified addition/doubling) and `scalar_mult` (double-and-add)

### 3. SHA-256 (All Other Security)
- **Password hashing**: `SHA-256(salt + password + salt)` with a 256-bit random salt
- **2FA PIN**: 6-digit PIN stored as `SHA-256(salt + pin + salt)`
- **Data integrity MAC**: `SHA-256(key + message + key)` tag on every row
- **Session tokens**: Signed with SHA-256 MAC, stored as `HttpOnly` cookies

### Role-Based Access Control (RBAC)
| Role | Permissions |
|------|------------|
| **Admin** | View all users, rotate keys, view audit logs, delete any post, assign roles |
| **User** | Create/edit/delete own posts, view/edit own profile |

### Key Management
- Per-user RSA and ECC key pairs stored encrypted in the database
- Admin can trigger **key rotation**: generates new keys, re-encrypts all data, archives old key versions

---

## 🗄️ Database Schema

All sensitive data stored as hex-encoded ciphertext — **nothing is in plaintext**:

```
users:
  username_enc   → RSA-2048 ciphertext
  email_enc      → RSA-2048 ciphertext
  phone_enc      → RSA-2048 ciphertext
  rsa_priv_enc   → XOR-masked RSA private key
  ecc_priv_enc   → XOR-masked ECC private key
  password_hash  → SHA-256 hash with salt
  pin_hash       → SHA-256 hashed 2FA PIN
  hmac_tag       → SHA-256 MAC integrity tag

posts:
  title_enc      → ECC ECIES ciphertext
  content_enc    → ECC ECIES ciphertext
  hmac_tag       → SHA-256 MAC integrity tag

key_store:       → Versioned key archive (rotation history)
audit_log:       → All security events with timestamp and IP
```

---

## 📚 Lab Notebook Alignment

| Lab | Algorithm | Key Functions Used |
|-----|-----------|-------------------|
| Lab 5 (RSA) | RSA-2048 | `extended_gcd`, `mod_inverse`, `_miller_rabin`, `_random_prime`, `_mod_exp` |
| Lab 7 (ECC) | ECC P-256 | `point_add` (unified), `scalar_mult` (double-and-add), `inverse_mod` |
| Lab 6 (Hashing) | SHA-256 | `sha256(salt + data + salt)` for passwords, PIN, MAC |
