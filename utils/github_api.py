import requests
import time
from typing import Optional

GITHUB_API_BASE = "https://api.github.com"

def _get_headers(token:Optional[str]=None)->dict:
    headers={"Accept":'application/vnd.github.v3+json'}
    if token:
        headers['Authorization']=f"token {token}"
    return headers

def fetch_user_profile(username: str, token: Optional[str]=None)->dict:
    url=f"{GITHUB_API_BASE}/users/{username}"
    try:
        resp=requests.get(url,headers=_get_headers(token),timeout=10)
        if resp.status_code==404:
            return {"error":f"User {username} not found."}
        if resp.status_code==403:
            return {"error": "GitHub API rate limit exceeded. Please wait or provide a token."}
        resp.raise_for_status()
        data=resp.json()
        return {
            "login": data.get("login",''),
            "name":data.get("name",""),
            "avatar_url": data.get("avatar_url",""),
            "bio":data.get("bio",""),
            "html_url":     data.get("html_url", ""),
            "company":      data.get("company") or "",
            "location":     data.get("location") or "",
            "blog":         data.get("blog") or "",
            "followers":    data.get("followers", 0),
            "following":    data.get("following", 0),
            "public_repos": data.get("public_repos", 0),
            "created_at":   data.get("created_at", ""),
            "updated_at":   data.get("updated_at", ""),
        }
    except requests.exceptions.ConnectionError:
        return {"error":"Network error."}
    except requests.exceptions.Timeout:
        return {"error": "Request timed out. GitHub may be slow — try again."}
    except Exception as e:
        return {"error": f"Unexpected error: {str(e)}"}
    
def fetch_user_repos(username:str, token:Optional[str]=None, max_repos:int =100)->list:
    repos=[]
    page=1
    per_page=30

    while len(repos)<max_repos:
        url = f"{GITHUB_API_BASE}/users/{username}/repos"
        params = {
            "sort": "updated",
            "direction": "desc",
            "per_page": per_page,
            "page": page
        }
        try:
            resp = requests.get(url, headers=_get_headers(token), params=params, timeout=10)
            if resp.status_code == 403:
                break  # Rate limited — return what we have
            resp.raise_for_status()
            page_data = resp.json()

            if not page_data:
                break
            for r in page_data:
                repos.append(parse_repo(r))

            if len(page_data)<per_page:
                break

            page+=1
            time.sleep(0.1)

        except Exception:
            break

    return repos[:max_repos]

def parse_repo(r:dict)->dict:
    return {
        "name":           r.get("name", ""),
        "description":    r.get("description") or "",
        "html_url":       r.get("html_url", ""),
        "language":       r.get("language") or "",
        "stars":          r.get("stargazers_count", 0),
        "forks":          r.get("forks_count", 0),
        "watchers":       r.get("watchers_count", 0),
        "open_issues":    r.get("open_issues_count", 0),
        "topics":         r.get("topics") or [],
        "has_readme":     r.get("has_readme", False),  # Not always reliable via list endpoint
        "size":           r.get("size", 0),            # Kilobytes
        "fork":           r.get("fork", False),
        "archived":       r.get("archived", False),
        "created_at":     r.get("created_at", ""),
        "updated_at":     r.get("updated_at", ""),
        "pushed_at":      r.get("pushed_at", ""),
        "default_branch": r.get("default_branch", "main"),
        "license":        (r.get("license") or {}).get("spdx_id", ""),
    }

def check_readme_exists(username:str, repo_name: str,token:Optional[str]=None)->bool:
    url=f"{GITHUB_API_BASE}/users/{username}/{repo_name}/readme"
    try:
        resp = requests.get(url, headers=_get_headers(token), timeout=5)
        return resp.status_code == 200
    except Exception:
        return False