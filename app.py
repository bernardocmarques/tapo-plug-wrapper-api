from fastapi import FastAPI, HTTPException
import json
from config import device_config

from tapo_plug import tapoPlugApi

app = FastAPI()


def make_device_info():
    return device_config


# API path prefix
API_PREFIX = "/api"


def get_device_state(device_info):
    """Return True if the device is ON, False if OFF. Raises Exception on failure."""
    # Try running getDeviceRunningInfo first
    resp = tapoPlugApi.getDeviceRunningInfo(device_info)
    try:
        data = json.loads(resp)
    except Exception:
        # sometimes the API returns a JSON string already, try parsing again or fallback
        raise Exception("Invalid JSON response from device")

    # Try common locations for the device state
    device_on = None
    if isinstance(data, dict) and 'result' in data and isinstance(data['result'], dict):
        # many tapo responses put device_on under result
        device_on = data['result'].get('device_on')

    # Fallback to getDeviceInfo
    if device_on is None:
        resp2 = tapoPlugApi.getDeviceInfo(device_info)
        try:
            data2 = json.loads(resp2)
            if isinstance(data2, dict) and 'result' in data2 and isinstance(data2['result'], dict):
                device_on = data2['result'].get('device_on')
        except Exception:
            pass

    if device_on is None:
        raise Exception('Could not determine device state from API responses')

    return bool(device_on)


@app.post(API_PREFIX + "/on")
def turn_on():
    try:
        device_info = make_device_info()
        resp = tapoPlugApi.plugOn(device_info)
        # tapoPlugApi returns the raw requests.Response or a JSON string depending on code path
        return {"status": "on", "response": resp}
    except ModuleNotFoundError:
        raise HTTPException(status_code=500, detail="Missing dependency: PyCryptodome (install with 'pip install pycryptodome')")
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post(API_PREFIX + "/off")
def turn_off():
    try:
        device_info = make_device_info()
        resp = tapoPlugApi.plugOff(device_info)
        return {"status": "off", "response": resp}
    except ModuleNotFoundError:
        raise HTTPException(status_code=500, detail="Missing dependency: PyCryptodome (install with 'pip install pycryptodome')")
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get(API_PREFIX + "/status")
def get_status():
    try:
        device_info = make_device_info()
        is_on = get_device_state(device_info)
        return {"status": "on" if is_on else "off"}
    except ModuleNotFoundError:
        raise HTTPException(status_code=500, detail="Missing dependency: PyCryptodome (install with 'pip install pycryptodome')")
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post(API_PREFIX + "/toggle")
def toggle():
    try:
        device_info = make_device_info()
        is_on = get_device_state(device_info)
        if is_on:
            resp = tapoPlugApi.plugOff(device_info)
            return {"status": "off", "response": resp}
        else:
            resp = tapoPlugApi.plugOn(device_info)
            return {"status": "on", "response": resp}
    except ModuleNotFoundError:
        raise HTTPException(status_code=500, detail="Missing dependency: PyCryptodome (install with 'pip install pycryptodome')")
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


if __name__ == '__main__':
    # Import uvicorn only when running as a script to avoid import-time failures
    import uvicorn

    # Run the app object directly (safer than a module string when executing the file)
    uvicorn.run(app, host='0.0.0.0', port=5001, reload=False)
