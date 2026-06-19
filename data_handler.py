import json
import os
from datetime import datetime

def create_session_folder(user_name):
    clean_name = user_name.replace(" ", "_").lower()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    folder_name = f"sessions/{clean_name}_{timestamp}"
    os.makedirs(folder_name, exist_ok=True)
    return folder_name

def save_user_data(messages, job_descriptions, folder):
    data = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "job_descriptions": job_descriptions,
        "conversation": messages
    }
    
    filename = f"{folder}/session_data.json"
    
    with open(filename, "w") as f:
        json.dump(data, f, indent=4)
    
    print(f"Session data saved to {filename}")
    return filename