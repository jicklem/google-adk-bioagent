# Multi-Agent for Bioinformatics

This repository contains a **Google ADK (Agent Development Kit) multi-agent system** built around a coordinating `LlmAgent` that delegates tasks to specialised sub-agents for data retrieval and analysis.

The system is designed to:

- Greet users
- Coordinate downstream tasks
- Delegate work to domain-specific agents (TCGA, GEO, biomedical literature search)

---

### Agents

| Agent | Responsibility |
|---|---|
| **Greeter** | User greeting and first interaction |
| **Coordinator** | Task orchestration and delegation |
| **TCGA Agent** | TCGA dataset interactions |
| **GEO Agent** | GEO dataset retrieval |
| **Bio Literature Search Agent** | Biomedical literature querying |

---

## 📦 Requirements

- Python **3.10+** (recommended)
- A Google ADK–compatible environment
- A valid **Google Gemini API key**

Dependencies are defined in:

```
requirements.txt
```

---

## 🛠️ Setup Instructions

### 1️⃣ Clone the repository

```bash
git clone https://github.com/<your-org>/<repo-name>.git
cd <repo-name>
```

### 2️⃣ Create and activate a virtual environment

**Windows (CMD):**

```bat
python -m venv venv
venv\Scripts\activate
```

**PowerShell:**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3️⃣ Install dependencies

```bash
python -m pip install -r requirements.txt
```

---

## 🔑 Generating a Google Gemini API Key

Google ADK uses **Gemini models**, which require an API key issued from **Google AI Studio**.

### Step-by-step

1. Go to **Google AI Studio**: https://aistudio.google.com/
2. Sign in with your Google account
3. Click **"Get API key"** or open: **View → API Keys**
4. Click **Create API Key**
5. Copy the generated key

---

## 🔐 Setting the API Key (Recommended)

### Option A: Environment variable (preferred)

**Windows (CMD):**

```bat
set GOOGLE_API_KEY=your_api_key_here
```

**PowerShell:**

```powershell
$env:GOOGLE_API_KEY="your_api_key_here"
```

### Option B: .env file (local development)

Create a file named `.env`:

```
GOOGLE_API_KEY=your_api_key_here
```

⚠️ Ensure `.env` is listed in `.gitignore`.

---

## 📄 MIT License

Copyright (c) 2026 jicklem

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
