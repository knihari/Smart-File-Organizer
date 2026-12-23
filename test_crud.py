
from api.backend_client import (
    get_files,
    add_file,
    update_file,
    delete_file
)

# CREATE
print("\n1. ADDING FILE")

file_data = {
    "name": "crud_test.txt",
    "path": "C:/Test/crud_test.txt",
    "extension": ".txt",
    "category": "Documents",
    "size": 3000
}

result = add_file(file_data)
print(result)

if not result or not result.get("success"):
    raise SystemExit("File creation failed. Stopping tests.")

file_id = result["data"]["_id"]

# READ
print("\n2. FETCHING FILES")
print(get_files())

# UPDATE
print("\n3. UPDATING FILE")

update_data = {
    "category": "Important Documents"
}

updated = update_file(file_id, update_data)
print(updated)

# DELETE
print("\n4. DELETING FILE RECORD")

deleted = delete_file(file_id)
print(deleted)

# VERIFY DELETE
print("\n5. VERIFYING DELETION")
print(get_files())
