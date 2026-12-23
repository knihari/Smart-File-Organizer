
from api.file_sync import (
    sync_file_to_backend,
    fetch_backend_files
)

# Use a real file that exists on your computer
test_file = r"C:\Users\kanch\OneDrive\Desktop\Smart_File_Organizer_Complete\test_files\sample.txt"

print("\n1. Synchronizing file...")

result = sync_file_to_backend(
    test_file,
    category="Documents"
)

print("\n2. Fetching files from MongoDB...")

files = fetch_backend_files()

for file in files:
    print(
        file["name"],
        "|",
        file["category"],
        "|",
        file["size"]
    )
