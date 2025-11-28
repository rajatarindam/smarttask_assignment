import requests

BASE_URL = "http://127.0.0.1:8000"  # backend URL

# --------------------
# USER AUTHENTICATION
# --------------------
def signup_user(name, email, password):
    url = f"{BASE_URL}/users/signup"
    payload = {"name": name, "email": email, "password": password}
    try:
        response = requests.post(url, json=payload, timeout=5)
        return response.json(), response.status_code
    except requests.exceptions.RequestException as e:
        return {"detail": str(e)}, 500
    except ValueError:
        return {"detail": "Invalid response from server"}, 500

def login_user(email, password):
    url = f"{BASE_URL}/users/login"
    payload = {"email": email, "password": password}
    try:
        response = requests.post(url, json=payload, timeout=5)
        return response.json(), response.status_code
    except requests.exceptions.RequestException as e:
        return {"detail": str(e)}, 500
    except ValueError:
        return {"detail": "Invalid response from server"}, 500

# --------------------
# TASKS ENDPOINTS (JWT protected)
# --------------------
def get_tasks(token):
    url = f"{BASE_URL}/tasks"
    headers = {"Authorization": f"Bearer {token}"}
    try:
        response = requests.get(url, headers=headers, timeout=5)
        if response.status_code == 200:
            return response.json() if response.content else [], response.status_code
        else:
            return response.json() if response.content else {"detail": "Unknown error"}, response.status_code
    except requests.exceptions.RequestException as e:
        return {"detail": str(e)}, 500
    except ValueError:
        return {"detail": "Invalid response from server"}, 500

def create_task(token, title, description, status="pending"):
    url = f"{BASE_URL}/tasks"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title, "description": description, "status": status}
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=5)
        return response.json(), response.status_code
    except requests.exceptions.RequestException as e:
        return {"detail": str(e)}, 500
    except ValueError:
        return {"detail": "Invalid response from server"}, 500

def update_task(token, task_id, title=None, description=None, status=None):
    url = f"{BASE_URL}/tasks/{task_id}"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {k: v for k, v in {"title": title, "description": description, "status": status}.items() if v is not None}
    try:
        response = requests.put(url, json=payload, headers=headers, timeout=5)
        return response.json(), response.status_code
    except requests.exceptions.RequestException as e:
        return {"detail": str(e)}, 500
    except ValueError:
        return {"detail": "Invalid response from server"}, 500

def delete_task(token, task_id):
    url = f"{BASE_URL}/tasks/{task_id}"
    headers = {"Authorization": f"Bearer {token}"}
    try:
        response = requests.delete(url, headers=headers, timeout=5)
        if response.content:
            return response.json(), response.status_code
        else:
            return {"detail": "Task deleted successfully"}, response.status_code
    except requests.exceptions.RequestException as e:
        return {"detail": str(e)}, 500
    except ValueError:
        return {"detail": "Invalid response from server"}, 500