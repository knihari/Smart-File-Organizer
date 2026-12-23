
import os

from api.backend_client import (
    get_files,
    add_file,
    update_file
)


def sync_files_to_backend(paths):
    """
    Synchronize local file information with MongoDB.
    Existing records are updated instead of duplicated.
    """

    result = get_files()

    if not result or not result.get("success"):
        return {
            "success": False,
            "message": "Could not fetch existing backend records."
        }

    existing_records = result.get("data", [])

    # Create a lookup using normalized file paths
    existing_by_path = {
        os.path.normcase(os.path.normpath(record["path"])): record
        for record in existing_records
        if record.get("path")
    }

    added = 0
    updated = 0
    failed = 0

    for path in paths:
        if not os.path.isfile(path):
            continue

        file_data = {
            "name": os.path.basename(path),
            "path": os.path.abspath(path),
            "extension": os.path.splitext(path)[1].lower(),
            "category": "Other",
            "size": os.path.getsize(path)
        }

        normalized_path = os.path.normcase(
            os.path.normpath(file_data["path"])
        )

        existing = existing_by_path.get(normalized_path)

        if existing:
            response = update_file(
                existing["_id"],
                file_data
            )

            if response and response.get("success"):
                updated += 1
            else:
                failed += 1

        else:
            response = add_file(file_data)

            if response and response.get("success"):
                added += 1

                # Remember the newly created record
                existing_by_path[normalized_path] = response["data"]
            else:
                failed += 1

    return {
        "success": True,
        "added": added,
        "updated": updated,
        "failed": failed
    }
