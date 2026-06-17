# Virtual Environment Guide

## ✅ Virtual Environment Created

A Python virtual environment (`.venv`) has been created for this project.

---

## 🔧 Why Use a Virtual Environment?

Virtual environments keep project dependencies isolated from your system Python, which:
- ✅ Prevents package conflicts between projects
- ✅ Makes the project portable
- ✅ Allows easy dependency management
- ✅ Keeps your system Python clean

---

## 🚀 How to Use the Virtual Environment

### Option 1: Using the Batch File (Easiest)

**Windows:**
```bash
activate_venv.bat
```

This will activate the venv and show you're ready to go.

### Option 2: Manual Activation

**Windows (CMD):**
```bash
.venv\Scripts\activate.bat
```

**Windows (PowerShell):**
```bash
.venv\Scripts\Activate.ps1
```

**Linux/Mac:**
```bash
source .venv/bin/activate
```

You'll see `(.venv)` appear in your terminal prompt when active.

---

## 📦 Installing Dependencies in venv

**After activating the virtual environment:**

```bash
pip install -r requirements.txt
```

This installs all packages ONLY in the virtual environment, not globally.

---

## 🎯 Running the App with venv

### Step 1: Activate venv
```bash
activate_venv.bat
```

### Step 2: Run Streamlit
```bash
streamlit run app/streamlit_app.py
```

---

## ⚠️ Current Status

**Important:** The packages are currently installed GLOBALLY on your system (not in the venv).

This works fine for now, but for a clean setup:

### To Move to Virtual Environment:

1. **Activate venv:**
   ```bash
   activate_venv.bat
   ```

2. **Install packages in venv:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the app from venv:**
   ```bash
   streamlit run app/streamlit_app.py
   ```

---

## 🔍 Checking if venv is Active

When the virtual environment is active, you'll see:
```
(.venv) D:\Projects\Website Projects\Multimodel_RAG_application>
```

The `(.venv)` prefix shows the venv is active.

---

## 📊 What's in the venv?

The virtual environment contains:
- `Scripts/` - Activation scripts and pip
- `Lib/` - Python packages installed in this venv
- `Include/` - Header files
- `pyvenv.cfg` - Configuration

---

## 🛑 Deactivating the venv

When you're done working:
```bash
deactivate
```

---

## 🔄 Current Project Status

**Your app is currently running using GLOBAL Python packages**, which is why it works.

**To switch to using the venv:**
1. Stop the current Streamlit app (Ctrl+C)
2. Activate venv: `activate_venv.bat`
3. Install packages: `pip install -r requirements.txt`
4. Run app: `streamlit run app/streamlit_app.py`

**Or continue using global packages** - it works either way! The venv is ready when you want to use it.

---

## 📝 Best Practice

For production/sharing:
- ✅ Use virtual environment
- ✅ Update requirements.txt if you add packages
- ✅ Share the venv creation steps in README

For personal/single-user:
- Either approach works fine
- Global install is simpler
- venv is cleaner and more professional

---

## 🎉 Summary

- ✅ Virtual environment created at `.venv/`
- ✅ Activation script available: `activate_venv.bat`
- ⚠️ Packages currently installed globally (working fine)
- 💡 Can switch to venv anytime by following steps above

**Your app is working perfectly with the current setup!**
