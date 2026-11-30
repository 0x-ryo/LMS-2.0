import os
import sys
import base64
import json
import urllib.request
import urllib.error

REPO = "0x-ryo/LMS-2.0"
BRANCH = "main"

def get_file_sha(file_path_in_repo, token):
    url = f"https://api.github.com/repos/{REPO}/contents/{file_path_in_repo}?ref={BRANCH}"
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "LMS2-Uploader"
    })
    try:
        with urllib.request.urlopen(req) as res:
            data = json.loads(res.read().decode())
            return data.get("sha")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise

def upload_file(local_path, repo_path, token):
    with open(local_path, "rb") as f:
        content_bytes = f.read()
    b64_content = base64.b64encode(content_bytes).decode("utf-8")
    sha = get_file_sha(repo_path, token)
    
    url = f"https://api.github.com/repos/{REPO}/contents/{repo_path}"
    payload = {
        "message": f"Upload {repo_path} for LMS 2.0 deployment",
        "content": b64_content,
        "branch": BRANCH
    }
    if sha:
        payload["sha"] = sha
        
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "LMS2-Uploader"
    }, method="PUT")
    
    with urllib.request.urlopen(req) as res:
        print(f"Uploaded: {repo_path} ({res.status})")

def upload_all(token):
    root_dir = os.path.dirname(os.path.abspath(__file__))
    files_to_upload = []
    
    # Root deployment files
    for f in ["requirements.txt", "run.py", "Dockerfile", "Procfile", "render.yaml", "README.md"]:
        p = os.path.join(root_dir, f)
        if os.path.exists(p):
            files_to_upload.append((p, f))
            
    # app/ files
    app_dir = os.path.join(root_dir, "app")
    for r, _, files in os.walk(app_dir):
        if "__pycache__" in r or "lms.db" in r:
            continue
        for f in files:
            full = os.path.join(r, f)
            rel = os.path.relpath(full, root_dir).replace("\\", "/")
            files_to_upload.append((full, rel))
            
    print(f"Total files to sync to {REPO}: {len(files_to_upload)}")
    for local_path, repo_path in files_to_upload:
        try:
            upload_file(local_path, repo_path, token)
        except Exception as e:
            print(f"Error uploading {repo_path}: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python upload_to_github.py <GITHUB_TOKEN>")
        sys.exit(1)
    upload_all(sys.argv[1].strip())
