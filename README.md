# Tapo Turbo API

A small FastAPI wrapper around the `tapo_plug` library to control TP-Link Tapo plugs.

Features
- POST /api/on — turn the plug on
- POST /api/off — turn the plug off
- GET  /api/status — returns `{ "status": "on" }` or `{ "status": "off" }`
- POST /api/toggle — toggle the plug (on -> off, off -> on)

Quick start (PowerShell)

1. Activate your virtualenv (if any):

```powershell
# From your project root
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
python -m pip install -r .\requirements.txt
# or (if the requirements are under your app folder):
python -m pip install -r .\<APP_DIR>\requirements.txt
```

3. Create the required configuration module

This application expects a Python module named `config.py` that exposes a dict called `device_config`.
Place `config.py` in the same directory as `app.py` (the application directory, shown below as `<APP_DIR>`). The app imports it with `from config import device_config` at startup, so the file must be on the Python import path when running the server.

Example `config.py` (required) — save this as `<APP_DIR>/config.py`:

```python
# Required configuration for the Tapo Turbo API

# device_config must be a dict with these keys:
device_config = {
    "tapoIp": "192.168.1.200",      # Device IP on your LAN
    "tapoEmail": "you@example.com", # Tapo account email used for the device
    "tapoPassword": "yourpassword",# Tapo account/device password
}
```

Important: the file must exist and define `device_config` exactly as above; the process will fail at startup if it cannot import this module. The application loads `device_config` at startup — to apply any changes to `config.py` you must restart the server.

4. Run the server

Run the server from the project root and tell uvicorn which directory contains `app.py` and `config.py`.
Replace `<APP_DIR>` with the directory name that contains `app.py`.

```powershell
# start uvicorn with the app directory set to <APP_DIR>
python -m uvicorn app:app --app-dir <APP_DIR> --host 0.0.0.0 --port 5000
```

Alternatively, run `app.py` directly from the application directory:

```powershell
cd <APP_DIR>
python app.py
```

API contract
- All endpoints return JSON.
- Success responses:
  - POST /api/on -> {"status": "on", "response": <raw device response>}
  - POST /api/off -> {"status": "off", "response": <raw device response>}
  - GET /api/status -> {"status": "on"} or {"status": "off"}
  - POST /api/toggle -> {"status": "on" | "off", "response": <raw device response>}
- Error responses are HTTP 500 with a JSON body: {"detail": "<error message>"}

Examples

Using curl:

```bash
curl http://127.0.0.1:5000/api/status
curl -X POST http://127.0.0.1:5000/api/on
curl -X POST http://127.0.0.1:5000/api/off
curl -X POST http://127.0.0.1:5000/api/toggle
```

Using PowerShell (Invoke-RestMethod):

```powershell
Invoke-RestMethod http://127.0.0.1:5000/api/status
Invoke-RestMethod -Method POST http://127.0.0.1:5000/api/on
```

Troubleshooting

- Missing or invalid `config.py`
  - Cause: the file `config.py` is missing, not on the Python import path, or `device_config` is not defined.
  - Fix: ensure the application directory contains `config.py` with the `device_config` dict shown above and run uvicorn with `--app-dir <APP_DIR>` or run the script from the application directory.

- ModuleNotFoundError: No module named 'Crypto'
  - Cause: the `pycryptodome` package (which exposes the `Crypto` namespace) is missing or a conflicting package named `crypto` (lowercase) is installed on Windows which shadows `Crypto`.
  - Fix:

```powershell
# uninstall conflicting lowercase package if present
python -m pip uninstall -y crypto
# install/reinstall pycryptodome
python -m pip install --force-reinstall pycryptodome
```

Security note

- Because the app imports a Python config module, do not use untrusted config files. Keep `config.py` out of source control or use environment-specific deployment secrets. If you'd like a safer, schema-validated approach (JSON/TOML + pydantic), I can switch the loader.

Notes / Next steps
- I can add a small endpoint to return the current (masked) config for verification, or convert the loader to pydantic for stricter validation.

License
- MIT
