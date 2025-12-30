# Setup Guide - Smart Attendance System

## Initial Setup

### 1. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 2. Configure Admin Credentials

#### Admin Email
The admin email is set in `app.py`:
```python
ADMIN_EMAIL = "ahan4096@gmail.com"  # Change this to your admin email
```

#### Admin Password
**IMPORTANT**: Change the default password in `app.py`:
```python
OWNER_PASSWORD = "admin123"  # ⚠️ CHANGE THIS to a strong password!
```

### 3. Configure Email (For Forgot Password Feature)

To enable email sending for password reset OTPs:

1. **Enable 2-Step Verification** on your Gmail account
   - Go to: https://myaccount.google.com/security
   - Enable 2-Step Verification

2. **Generate an App Password**
   - Go to: https://myaccount.google.com/apppasswords
   - Select "Mail" and "Other (Custom name)"
   - Name it "Smart Attendance System"
   - Copy the 16-character password

3. **Set Environment Variables**

   **Windows PowerShell (Temporary - for current session):**
   ```powershell
   $env:SMTP_EMAIL="your-email@gmail.com"
   $env:SMTP_PASSWORD="your-app-password"
   ```

   **Windows (Permanent):**
   - Search for "Environment Variables" in Windows
   - Add `SMTP_EMAIL` and `SMTP_PASSWORD` to User variables
   - Restart VS Code/terminal after setting

   **Linux/Mac:**
   ```bash
   export SMTP_EMAIL="your-email@gmail.com"
   export SMTP_PASSWORD="your-app-password"
   ```

### 4. Run the Application
```powershell
python app.py
```

The server will start on `http://localhost:5000`

## Security Notes

- ⚠️ **Never commit credentials to Git**
- ✅ Use environment variables for sensitive data
- ✅ Change the default admin password
- ✅ The `.gitignore` file prevents committing sensitive files
- ✅ App Passwords are safer than regular passwords (can be revoked individually)

## Default Credentials (CHANGE THESE!)

- **Admin Email**: `ahan4096@gmail.com` (change in `app.py`)
- **Default Password**: `admin123` (change in `app.py`)

## Troubleshooting

### Email not sending?
- Check that environment variables are set: `echo $env:SMTP_EMAIL` (PowerShell)
- Verify App Password is correct (no spaces)
- Check that 2-Step Verification is enabled
- OTP will be printed to console if email fails (for development)

### Login not working?
- Make sure you're using the correct admin email
- Verify the password matches what's in `app.py`

