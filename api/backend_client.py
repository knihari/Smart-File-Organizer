
import requests

BASE_URL = "http://127.0.0.1:5000/api"


# READ: Get all files
def get_files():
    try:
        response = requests.get(
            f"{BASE_URL}/files",
            timeout=10
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        print("GET Error:", error)
        return None


# CREATE: Add a new file
def add_file(file_data):
    try:
        response = requests.post(
            f"{BASE_URL}/files",
            json=file_data,
            timeout=10
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        print("POST Error:", error)
        return None


# UPDATE: Update file information
def update_file(file_id, update_data):
    try:
        response = requests.put(
            f"{BASE_URL}/files/{file_id}",
            json=update_data,
            timeout=10
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        print("PUT Error:", error)
        return None


# DELETE: Delete a database record
def delete_file(file_id):
    try:
        response = requests.delete(
            f"{BASE_URL}/files/{file_id}",
            timeout=10
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        print("DELETE Error:", error)
        return None
