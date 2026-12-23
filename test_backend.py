

from api.backend_client import get_files, add_file

file_data = {
    "name": "python_test.txt",
    "path": "C:/Test/python_test.txt",
    "extension": ".txt",
    "category": "Documents",
    "size": 2048
}

print("Adding file to MongoDB...")

result = add_file(file_data)
print(result)

print("\nFetching files from MongoDB...")

files = get_files()
print(files)
