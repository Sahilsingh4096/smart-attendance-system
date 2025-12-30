# Running in VS Code - Step by Step Guide

## Method 1: Using the Debugger (Recommended)

### Step 1: Open the Project
1. Open VS Code
2. Click **File → Open Folder**
3. Navigate to: `C:\Users\Sahil Singh\OneDrive\Desktop\smart attendance system`
4. Click **Select Folder**

### Step 2: Select Python Interpreter
1. Press `Ctrl+Shift+P` (or `Cmd+Shift+P` on Mac)
2. Type: `Python: Select Interpreter`
3. Choose the interpreter from your `.venv` folder:
   - Look for: `.venv\Scripts\python.exe`
   - If not visible, click "Enter interpreter path" and browse to:
     `C:\Users\Sahil Singh\OneDrive\Desktop\smart attendance system\.venv\Scripts\python.exe`

### Step 3: Install Dependencies (if not done)
1. Open the integrated terminal: `Ctrl+`` (backtick) or **Terminal → New Terminal**
2. Make sure the virtual environment is activated (you should see `(.venv)` in the prompt)
3. If not activated, run:
   ```powershell
   .\.venv\Scripts\activate
   ```
4. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

### Step 4: Run the Flask App
1. Open `app.py` in the editor
2. Go to the **Run and Debug** panel:
   - Click the debug icon in the sidebar (or press `Ctrl+Shift+D`)
   - Or use: **Run → Start Debugging** (or press `F5`)
3. Select **"Python: Flask"** from the dropdown at the top
4. Click the green play button (or press `F5`)
5. The server will start and you'll see output in the **Debug Console** or **Terminal**
6. Open your browser to: **http://localhost:5000**

### Step 5: Stop the Server
- Press `Shift+F5` or click the stop button in the debug toolbar

---

## Method 2: Using the Integrated Terminal

### Step 1: Open Terminal
- Press `` Ctrl+` `` (backtick) or go to **Terminal → New Terminal**

### Step 2: Activate Virtual Environment
```powershell
.\.venv\Scripts\activate
```

### Step 3: Run the App
```powershell
python app.py
```

### Step 4: Open Browser
- Navigate to: **http://localhost:5000**

### Step 5: Stop the Server
- Press `Ctrl+C` in the terminal

---

## Method 3: Using the Run Button (Python Extension)

1. Open `app.py`
2. Click the **▶ Run Python File** button in the top-right corner
3. Or right-click in the editor and select **Run Python File in Terminal**

---

## Troubleshooting

### "Python interpreter not found"
- Install the Python extension in VS Code
- Make sure Python is installed on your system
- Select the correct interpreter (see Step 2 above)

### "Module not found" errors
- Make sure the virtual environment is activated
- Install dependencies: `pip install -r requirements.txt`

### Port 5000 already in use
- Close other applications using port 5000
- Or change the port in `app.py` (last line):
  ```python
  app.run(debug=True, host='0.0.0.0', port=5001)  # Change to 5001
  ```

### Camera not working in browser
- Make sure you grant camera permissions
- Try a different browser (Chrome, Firefox, Edge)
- Check if the camera is being used by another application

### Debugging Tips
- Set breakpoints by clicking left of line numbers
- Use the **Debug Console** to inspect variables
- Check the **Terminal** for Flask output and errors

---

## Quick Reference

| Action | Shortcut |
|--------|----------|
| Start Debugging | `F5` |
| Stop Debugging | `Shift+F5` |
| Open Terminal | `` Ctrl+` `` |
| Select Interpreter | `Ctrl+Shift+P` → "Python: Select Interpreter" |
| Run Python File | Click ▶ button or right-click → Run |

---

## Recommended VS Code Extensions

1. **Python** (by Microsoft) - Essential for Python development
2. **Python Debugger** - For debugging support
3. **Pylance** - Enhanced IntelliSense for Python

These are usually installed automatically when you open a Python file in VS Code.

