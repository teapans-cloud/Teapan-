import csv
import json
import os
from pathlib import Path

import requests
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent         
BASE_URL = "https://jsonplaceholder.typicode.com"

EMPLOYEES_CSV = """id,name,department,salary,city
1,Arun,Sales,30000,Chennai
2,Priya,HR,45000,Chennai
3,Rahul,IT,60000,Bangalore
4,Divya,IT,75000,Chennai
5,Karthik,Finance,90000,Mumbai
6,Meena,Sales,52000,Bangalore
7,Suresh,IT,68000,Chennai
8,Anitha,HR,48000,Mumbai
"""

def setup_project_files():
    req = BASE_DIR / "requirements.txt"
    if not req.exists():
        req.write_text("requests\npython-dotenv\npandas\nmatplotlib\nnumpy\n")

    gitignore = BASE_DIR / ".gitignore"
    lines = gitignore.read_text().splitlines() if gitignore.exists() else []
    if ".env" not in lines:                                  # keep secrets out of Git
        gitignore.write_text("\n".join(lines + [".env", "venv/", "__pycache__/"]) + "\n")

    env = BASE_DIR / ".env"
    if not env.exists():
        env.write_text("API_KEY=replace_with_your_real_key\n")  

    emp = BASE_DIR / "employees.csv"
    if not emp.exists():
        emp.write_text(EMPLOYEES_CSV)

def process_employees():
    with open(BASE_DIR / "employees.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    for row in rows:                                         
        row["id"] = int(row["id"])
        row["salary"] = int(row["salary"])

    with open(BASE_DIR / "employees.json", "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2)

    high = [r for r in rows if r["salary"] > 50000]
    with open(BASE_DIR / "high_earners.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(high)

    print(f"Rows read: {len(rows)} | High earners: {len(high)}")

def load_api_key():
    load_dotenv(BASE_DIR / ".env")
    key = os.getenv("API_KEY")
    if key:
        print(f"API_KEY loaded (hidden): {'*' * 8}{key[-2:]}") 
    else:
        print("API_KEY not found in .env")
    return key

def fetch_users():
    try:
        resp = requests.get(f"{BASE_URL}/users", timeout=5)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.Timeout:
        print("Error: request timed out after 5 seconds")
    except requests.exceptions.ConnectionError:
        print("Error: could not connect to the server (check your internet)")
    except requests.exceptions.HTTPError as err:
        print("HTTP error:", err)
    return []


def check_missing_user():
    try:
        resp = requests.get(f"{BASE_URL}/users/9999", timeout=5)
        if resp.status_code == 404:
            print("/users/9999 -> 404 Not found")
        else:
            print(f"/users/9999 -> {resp.status_code}")
    except requests.exceptions.Timeout:
        print("/users/9999 -> request timed out")
    except requests.exceptions.ConnectionError:
        print("/users/9999 -> connection error")

def parse_and_save(users):
    parsed = []
    for u in users:
        parsed.append({
            "id": u.get("id"),
            "name": u.get("name"),
            "email": u.get("email"),
            "city": u.get("address", {}).get("city"),                       
            "lat": u.get("address", {}).get("geo", {}).get("lat"),          
            "company": u.get("company", {}).get("name"),
        })
    with open(BASE_DIR / "users.json", "w", encoding="utf-8") as f:
        json.dump(parsed, f, indent=2)
    print(f"Saved {len(parsed)} users to users.json")


def main():
    setup_project_files()
    process_employees()
    load_api_key()

    users = fetch_users()
    for u in users[:3]:
        print(f"{u.get('id')} - {u.get('name')} - {u.get('email')}")

    check_missing_user()

    if users:
        parse_and_save(users)
    else:
        print("No users fetched, so users.json was not written")


if __name__ == "__main__":
    main()