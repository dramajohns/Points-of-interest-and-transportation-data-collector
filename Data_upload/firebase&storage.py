# -*- coding: utf-8 -*-
"""
Created on Wed Sep 13 23:21:27 2023

@author: fedib
"""
import os
import firebase_admin
from firebase_admin import credentials, firestore, storage
# from google.cloud import storage as google_storage 
cred = credentials.Certificate("C:/STUDY/GITHUB CODES/open_data/analyticsplatform-392414-e84ecbe78c14.json")

firebase_admin.initialize_app(cred, {
    'storageBucket': 'analyticsplatform-392414.appspot.com'
})

def clean_filename(filename):
    return filename.replace(" ", "-").replace("_", " ").replace(".json", "")
def clean_description(filename):
    name=clean_filename(filename).split(' ')
    try :
        return f'All {name[2]} lines in the state of {name[1]}, {name[0]}.'
    except IndexError:
        return ""
def main() :
    # storage_app = firebase_admin.initialize_app(cred)
    bucket_name = 'analyticsplatform-392414.appspot.com'
    db = firestore.client()
    bucket = storage.bucket(bucket_name)
    collection_name = "files"
    file_collection = db.collection(collection_name)
    # =============================================================================
    local_folder_path = "C:/STUDY/GITHUB CODES/open_data/dataset/data by state/Netherlands" # change to local data path 
    # =============================================================================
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
                'keywords':[clean_filename(file).split(' ')[0],clean_filename(file).split(' ')[1],clean_filename(file).split(' ')[2]],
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