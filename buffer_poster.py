import os
import requests
import json
import base64
import sys

# --- CONFIGURATION ---
# It's recommended to set these as environment variables
BUFFER_TOKEN = os.environ.get("BUFFER_ACCESS_TOKEN", "YOUR_BUFFER_ACCESS_TOKEN")
FREEIMAGE_API_KEY = os.environ.get("FREEIMAGE_API_KEY", "YOUR_FREEIMAGE_API_KEY")

# List of Buffer Channel IDs to post to simultaneously
CHANNEL_IDS = [
    # "68f018c0669affb4c97156df", 
    # Add your channel IDs here
]

POST_TEXT = "YOUR_MAIN_POST_TEXT_HERE"

# Media Options (Provide ONE: either local image path OR a web link, or leave None)
IMAGE_PATH = None  # e.g., "./my_image.png"
LINK_URL = None    # e.g., "https://example.com/article"

# Scheduling Options
# mode can be: "shareNow", "addToQueue", or "customScheduled"
SCHEDULE_MODE = "shareNow" 
# If customScheduled, provide an ISO 8601 DateTime string. Otherwise None.
DUE_AT = None # e.g., "2026-06-15T09:00:00Z" 

# Twitter Threads (List of strings). Will only apply to Twitter channels.
THREAD_REPLIES = [
    # "This is reply number 1",
    # "This is reply number 2"
]
# --------------------------------------------------------

def upload_image(image_path):
    print(f"Uploading image: {image_path}...")
    url = "https://freeimage.host/api/1/upload"
    data = {"key": FREEIMAGE_API_KEY, "action": "upload"}
    
    with open(image_path, "rb") as file:
        payload = {"source": base64.b64encode(file.read()).decode("utf-8")}
        data.update(payload)
        response = requests.post(url, data=data)
        response.raise_for_status()
        return response.json()["image"]["url"]

def build_assets():
    if IMAGE_PATH and os.path.exists(IMAGE_PATH):
        img_url = upload_image(IMAGE_PATH)
        return [{"image": {"url": img_url}}]
    elif LINK_URL:
        return [{"link": {"url": LINK_URL}}]
    return []

def post_to_buffer(channel_id, assets):
    print(f"\n--- Posting to Channel: {channel_id} ---")
    url = "https://api.buffer.com/1/graphql"
    headers = {
        "Authorization": f"Bearer {BUFFER_TOKEN}",
        "Content-Type": "application/json"
    }
    
    mutation = """
    mutation CreatePost($input: CreatePostInput!) {
      createPost(input: $input) {
        ... on PostActionSuccess {
          post {
            id
            status
            channelService
          }
        }
      }
    }
    """
    
    input_data = {
        "text": POST_TEXT,
        "channelId": channel_id,
        "schedulingType": "automatic",
        "mode": SCHEDULE_MODE,
        "assets": assets
    }
    
    if SCHEDULE_MODE == "customScheduled" and DUE_AT:
        input_data["dueAt"] = DUE_AT
        
    # Append Threaded Replies if they exist (usually specific to Twitter)
    if THREAD_REPLIES and len(THREAD_REPLIES) > 0:
        formatted_threads = [{"text": reply, "assets": []} for reply in THREAD_REPLIES]
        input_data["metadata"] = {
            "twitter": {
                "thread": formatted_threads
            }
        }
        
    payload = {
        "query": mutation,
        "variables": {"input": input_data}
    }
    
    response = requests.post(url, headers=headers, json=payload)
    response_json = response.json()
    
    if "errors" in response_json:
        print(f"GraphQL Error for channel {channel_id}: {json.dumps(response_json['errors'], indent=2)}")
        return
        
    post_data = response_json.get("data", {}).get("createPost", {}).get("post", {})
    if not post_data:
        print(f"Unknown response: {response_json}")
        return
        
    status = post_data.get("status")
    if status == "error":
        print("Post failed. Querying specific error message...")
        fetch_error(post_data.get("id"), headers)
    else:
        print(f"Success! [{post_data.get('channelService')}] Post ID: {post_data.get('id')}, Status: {status}")

def fetch_error(post_id, headers):
    query = f"""
    query {{ 
      post(input: {{ id: "{post_id}" }}) {{ 
        error {{ message rawError }}
      }} 
    }}
    """
    res = requests.post("https://api.buffer.com/1/graphql", headers=headers, json={"query": query})
    print(json.dumps(res.json(), indent=2))

if __name__ == "__main__":
    if BUFFER_TOKEN == "YOUR_BUFFER_ACCESS_TOKEN":
        print("Please configure your BUFFER_TOKEN.")
        sys.exit(1)
        
    if not CHANNEL_IDS:
        print("Please configure at least one Channel ID in CHANNEL_IDS.")
        sys.exit(1)

    try:
        final_assets = build_assets()
        for ch_id in CHANNEL_IDS:
            post_to_buffer(ch_id, final_assets)
    except Exception as e:
        print(f"Workflow encountered an error: {e}")