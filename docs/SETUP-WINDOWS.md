# Emma — Windows Setup Guide

This guide walks you through getting Emma running on a fresh Windows machine.
It assumes **no prior development tools are installed**. Follow each step in
order. If something fails, skip to the **Troubleshooting** section at the
bottom.

> Total time: about **30–45 minutes** (most of it is downloads).
> You will need: a Windows 10 or 11 PC, an internet connection, and admin
> rights to install software.

---

## What you're installing and why

Emma has three parts that all need to run on your machine:

| Part | What it is | What it needs |
|------|------------|---------------|
| **Frontend** | The desktop app window (React + Tauri) | Node.js, Yarn, Rust |
| **Backend** | The Python API that talks to Google's AI | Python 3, a Google service account |
| **Secrets** | Google Cloud credentials | `.env` file + `service-account.json` (get from Mubasher) |

You'll install the tools once. After that, starting Emma is just two commands.

---

## Step 1 — Install Git (if you don't have it)

You probably already have Git since you cloned the repo. If not:

1. Download: <https://git-scm.com/download/win>
2. Run the installer. Click **Next** on every screen (defaults are fine).

To check it worked, open **Command Prompt** (press `Win` key, type `cmd`,
press Enter) and run:

```
git --version
```

You should see something like `git version 2.45.0`.

---

## Step 2 — Install Node.js

Node.js runs the frontend.

1. Download the **LTS** version: <https://nodejs.org/en/download>
2. Run the installer. Click **Next** through everything (defaults are fine).
3. **Important:** when it asks "Tools for Native Modules," leave the
   checkbox **unchecked**. We're installing those tools separately in Step 4.

To check it worked, open a **new** Command Prompt (close any old ones first)
and run:

```
node --version
```

You should see `v20.x.x` or higher.

---

## Step 3 — Install Yarn

Yarn manages the frontend's JavaScript packages. We use Yarn (not npm).

In Command Prompt, run:

```
npm install -g yarn
```

To check:

```
yarn --version
```

You should see `1.22.x`.

---

## Step 4 — Install the Microsoft C++ Build Tools

Rust (the next step) needs these to compile the Tauri desktop wrapper on
Windows. **Don't skip this — Rust will fail without it.**

1. Download: <https://visualstudio.microsoft.com/visual-cpp-build-tools/>
2. Run the installer. When the **Workloads** screen appears, check
   **"Desktop development with C++"** (the box on the left).
3. On the right side, make sure these are checked (they usually are by default):
   - MSVC v143 - VS 2022 C++ x64/x86 build tools
   - Windows 11 SDK (or Windows 10 SDK if you're on Windows 10)
4. Click **Install**. This takes 10–15 minutes and uses about 6 GB of disk.
5. When it finishes, **restart your computer**. (Yes, really. Rust won't
   detect the tools otherwise.)

---

## Step 5 — Install Rust

Rust compiles the Tauri shell that wraps the desktop app.

1. Download: <https://www.rust-lang.org/tools/install> — click
   **rustup-init.exe** (64-bit).
2. Run it. A black terminal window opens.
3. Press **Enter** to accept the default installation. Wait for it to finish.
4. Close that window.

Open a **new** Command Prompt and check:

```
rustc --version
```

You should see `rustc 1.x.x`.

---

## Step 6 — Install Python

The backend (`emma-api`) is written in Python.

1. Download Python 3.11 or 3.12: <https://www.python.org/downloads/windows/>
2. Run the installer.
3. **Critical:** on the first screen, check the box **"Add python.exe to
   PATH"** at the bottom. If you miss this, you'll have to reinstall.
4. Click **Install Now**. Wait for it to finish.

Open a **new** Command Prompt and check:

```
python --version
```

You should see `Python 3.11.x` or `3.12.x`.

---

## Step 7 — Get the secret files from Mubasher

Two files are **not** in the repo (they contain credentials). Ask Mubasher
to send them via Slack/email:

- `emma-api/.env`
- `emma-api/service-account.json`

After you receive them, place them in the `emma-api` folder inside the repo.
The folder structure should look like:

```
emma-tauri\
├── emma-api\
│   ├── .env                    ← put here
│   ├── service-account.json    ← put here
│   ├── app.py
│   └── ...
├── src\
└── ...
```

---

## Step 8 — Install the frontend packages

Open Command Prompt and navigate to the project folder. Replace the path
below with where you cloned the repo:

```
cd C:\Users\YourName\projects\emma-tauri
```

Then install the JavaScript dependencies:

```
yarn install
```

This takes 2–5 minutes and downloads about 500 MB into `node_modules\`.

---

## Step 9 — Set up the Python backend

Still in the project root, run these commands one at a time:

```
cd emma-api
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
cd ..
```

What that does, line by line:

1. Move into the backend folder.
2. Create an isolated Python environment named `venv`.
3. Activate it (you'll see `(venv)` appear in your prompt).
4. Install all the Python packages Emma needs.
5. Move back to the project root.

This takes 2–5 minutes.

---

## Step 10 — Run Emma

You need **two terminals open at the same time**: one for the backend, one
for the desktop app.

### Terminal 1 — Start the backend

In the project root, double-click **`start-backend.bat`** in File Explorer,
**or** run this in Command Prompt:

```
start-backend.bat
```

You should see:

```
Starting EMMA API on http://localhost:8080 ...
INFO:     Uvicorn running on http://0.0.0.0:8080
```

**Leave this window open.** Closing it stops the backend.

### Terminal 2 — Start the desktop app

Open a **second** Command Prompt, navigate to the project folder again, and
run:

```
yarn tauri dev
```

The first time you run this, Rust compiles the Tauri shell. This takes
**5–15 minutes**. You'll see a lot of `Compiling ...` lines. Don't worry,
this only happens once — future runs take 10–20 seconds.

When it's done, the **Emma desktop app window opens automatically**.

---

## You're done

To run Emma in the future, you only need to:

1. Double-click `start-backend.bat`
2. In a Command Prompt: `yarn tauri dev`

---

## Troubleshooting

### `'yarn' is not recognized as an internal or external command`
You opened the same terminal that was running before you installed
Node/Yarn. Close it and open a **new** Command Prompt.

### `error: linker 'link.exe' not found` when running `yarn tauri dev`
You skipped Step 4 or didn't restart after installing the C++ Build Tools.
Go back to Step 4, then restart your computer.

### `python is not recognized`
You forgot to check **"Add python.exe to PATH"** in Step 6. Reinstall
Python from <https://www.python.org/downloads/windows/> and check the box
this time.

### `ModuleNotFoundError: No module named 'fastapi'` (or similar) when starting backend
The Python virtual environment wasn't activated. Make sure
`start-backend.bat` shows `(venv)` in its prompt, or re-run Step 9.

### Backend starts but the app says "connection refused"
The backend isn't running, or it's running on a different port. Check the
backend terminal — it should say `Uvicorn running on http://0.0.0.0:8080`.

### `google.auth.exceptions.DefaultCredentialsError` in the backend
The `service-account.json` file is missing or in the wrong place. Confirm
it's at `emma-tauri\emma-api\service-account.json` (Step 7).

### `Permission denied` when running `yarn install` or `pip install`
Right-click Command Prompt and choose **"Run as administrator"**.

### Anything else
Send Mubasher the **last 30 lines** of whichever terminal showed the
error. Don't screenshot — copy the text.
