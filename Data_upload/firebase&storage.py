# -*- coding: utf-8 -*-
"""
Firebase Storage Upload Utility

Uploads JSON files to Firebase Storage and creates Firestore metadata entries.

@author: fedib
"""
import os
from pathlib import Path

import firebase_admin
from firebase_admin import credentials, firestore, storage

# Get the project root directory
PROJECT_ROOT = Path(__file__).parent.parent

# Firebase configuration from environment variables
FIREBASE_CREDS_PATH = os.environ.get(
    "FIREBASE_CREDENTIALS_PATH",
    str(PROJECT_ROOT / "firebase-credentials.json")
)
FIREBASE_STORAGE_BUCKET = os.environ.get(
    "FIREBASE_STORAGE_BUCKET",
    "analyticsplatform-392414.appspot.com"
)

if not Path(FIREBASE_CREDS_PATH).exists():
    raise FileNotFoundError(
        f"Firebase credentials file not found at: {FIREBASE_CREDS_PATH}\n"
        "Set FIREBASE_CREDENTIALS_PATH environment variable or place the file in the project root."
    )

cred = credentials.Certificate(FIREBASE_CREDS_PATH)
firebase_admin.initialize_app(cred, {
    'storageBucket': FIREBASE_STORAGE_BUCKET
})

def clean_filename(filename):
    return filename.replace(" ", "-").replace("_", " ").replace(".json", "")
def clean_description(filename):
    name=clean_filename(filename).split(' ')
    try :
        return f'All {name[2]} lines in the state of {name[1]}, {name[0]}.'
    except IndexError:
        return ""
def main():
    db = firestore.client()
    bucket = storage.bucket(FIREBASE_STORAGE_BUCKET)
    collection_name = "files"
    file_collection = db.collection(collection_name)

    # Local folder path - change this to your data directory
    # Can also be set via LOCAL_DATA_PATH environment variable
    local_folder_path = os.environ.get(
        "LOCAL_DATA_PATH",
        str(PROJECT_ROOT / "dataset" / "data by state" / "Netherlands")
    )
    destination_folder_path = "transport/"
    user_id = 'transport'
    # Iterate through files in the local folder and upload them
    for root, dirs, files in os.walk(local_folder_path):
        for file in files:
            # =================== upload Local files to Storage =================
            local_file_path = os.path.join(root, file)
            local_file_path= local_file_path.replace('\\', "/" )
            # remote_file_path = os.path.join(destination_folder_path, file)
            remote_file_path = os.path.join(destination_folder_path, file)
            remote_file_path= remote_file_path.replace('\\', "/" )
            # remote_file_path = os.path.join(os.path.relpath(root, local_folder_path), file)
            blob = bucket.blob(remote_file_path)
            blob.upload_from_filename(local_file_path)
            # ================ create Firebase files from Storage =============
            file_data = {
                'access': ['all'],
                'description':clean_description(file),
                "title": clean_filename(file),
                "size": blob.size,
                'url': f'gs://{bucket_name}/{user_id}/{file}',
                'uploader' :'UM',
                'lastchange': firestore.SERVER_TIMESTAMP,
                "firstupload":firestore.SERVER_TIMESTAMP,
                'keywords':[keyword for segment in clean_filename(file).split() for keyword in segment.split('-')],
                'org': 'UM',
                'orgviewer':['all'],
                'price': 0,
                'filetype': 'JSON'
                # Add more fields as needed
            }
            # Add a file to Firestore
            file_ref = file_collection.document(file)
            # Upload the data to the file
            file_ref.set(file_data)
    print("Done")
    
if __name__ == "__main__":
    main()