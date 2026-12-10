from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import json
import os
import secrets
import string
from datetime import datetime
import requests
import base64

app = Flask(__name__)
app.secret_key = "hydraauth_secret_key_123"

# JSONBin.io Configuration
# Sign up at https://jsonbin.io/ to get your API key and create a bin
JSONBIN_API_KEY = "$2a$10$n2PTLN3j69iYz9trxPneT.jIWtN4iEFnjKRQ437dAQg.7Wdi9CNAS"  # Replace with your actual API key
JSONBIN_BIN_ID = "69a19c0bae596e708f4f5817"  # Replace with your bin ID
JSONBIN_API_URL = f"https://api.jsonbin.io/v3/b/69a19c0bae596e708f4f5817"
JSONBIN_HEADERS = {
    "Content-Type": "application/json",
    "X-Master-Key": JSONBIN_API_KEY
}


# =========================
# Generate API KEY
# =========================
def generate_api_key():
    prefix = "ems_"
    chars = string.ascii_letters + string.digits
    return prefix + ''.join(secrets.choice(chars) for _ in range(32))


# =========================
# Load data from JSONBin
# =========================
def load_data_from_file():
    try:
        # Fetch data from JSONBin
        response = requests.get(JSONBIN_API_URL, headers=JSONBIN_HEADERS)
        
        if response.status_code == 200:
            data = response.json()
            # JSONBin returns data in a 'record' field
            if 'record' in data:
                data = data['record']
            else:
                data = data
        else:
            # If bin doesn't exist or error, create default data
            print(f"Error fetching from JSONBin: {response.status_code}")
            data = get_default_data()
            # Try to create/update the bin with default data
            save_data_to_file(data)
            
    except Exception as e:
        print(f"Exception while loading from JSONBin: {e}")
        data = get_default_data()
    
    # Backward compatibility — agar purani JSON mein messages nahi hai
    if "messages" not in data:
        data["messages"] = {
            "login_success": "Login successful! Welcome back.",
            "wrong_password": "Incorrect password. Please try again.",
            "wrong_username": "Username not found. Please check and try again.",
            "user_paused": "Your account has been paused. Contact support.",
            "hwid_mismatch": "Hardware ID mismatch. Unauthorized device.",
            "user_not_found": "No account found with the provided credentials.",
            "wrong_application": "This application is not authorized or does not exist."
        }
        save_data_to_file(data)
    
    return data


def get_default_data():
    """Return default data structure"""
    return {
        "users": [],
        "applications": [],
        "messages": {
            "login_success": "Login successful! Welcome back.",
            "wrong_password": "Incorrect password. Please try again.",
            "wrong_username": "Username not found. Please check and try again.",
            "user_paused": "Your account has been paused. Contact support.",
            "hwid_mismatch": "Hardware ID mismatch. Unauthorized device.",
            "user_not_found": "No account found with the provided credentials.",
            "wrong_application": "This application is not authorized or does not exist."
        }
    }


# =========================
# Save data to JSONBin
# =========================
def save_data_to_file(data):
    try:
        # Update the entire bin with new data
        response = requests.put(
            JSONBIN_API_URL,
            headers=JSONBIN_HEADERS,
            json=data
        )
        
        if response.status_code == 200:
            print("Data successfully saved to JSONBin")
            return True
        else:
            print(f"Error saving to JSONBin: {response.status_code} - {response.text}")
            
            # If bin doesn't exist (404), try to create a new one
            if response.status_code == 404:
                return create_new_bin(data)
            
            return False
            
    except Exception as e:
        print(f"Exception while saving to JSONBin: {e}")
        return False


def create_new_bin(data):
    """Create a new bin if the current one doesn't exist"""
    global JSONBIN_BIN_ID, JSONBIN_API_URL
    
    try:
        # Create a new bin
        create_url = "https://api.jsonbin.io/v3/b"
        headers = {
            "Content-Type": "application/json",
            "X-Master-Key": JSONBIN_API_KEY,
            "X-Bin-Name": "hydra_auth_data"
        }
        
        response = requests.post(create_url, headers=headers, json=data)
        
        if response.status_code == 200 or response.status_code == 201:
            result = response.json()
            JSONBIN_BIN_ID = result['metadata']['id']
            JSONBIN_API_URL = f"https://api.jsonbin.io/v3/b/{JSONBIN_BIN_ID}"
            
            # Save the new bin ID to a local file for future reference
            with open("jsonbin_config.txt", "w") as f:
                f.write(f"BIN_ID: {JSONBIN_BIN_ID}\n")
                f.write(f"API_URL: {JSONBIN_API_URL}\n")
            
            print(f"New bin created with ID: {JSONBIN_BIN_ID}")
            print("Please update your JSONBIN_BIN_ID variable with this ID")
            
            return True
        else:
            print(f"Error creating bin: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"Exception creating new bin: {e}")
        return False


# =========================
# Try to load saved bin ID from config
# =========================
def load_jsonbin_config():
    """Load JSONBin configuration from local file if exists"""
    global JSONBIN_BIN_ID, JSONBIN_API_URL
    
    if os.path.exists("jsonbin_config.txt"):
        try:
            with open("jsonbin_config.txt", "r") as f:
                lines = f.readlines()
                for line in lines:
                    if line.startswith("BIN_ID:"):
                        JSONBIN_BIN_ID = line.split(":")[1].strip()
                    elif line.startswith("API_URL:"):
                        JSONBIN_API_URL = line.split(":")[1].strip()
            
            # Update the API URL with the loaded bin ID
            JSONBIN_API_URL = f"https://api.jsonbin.io/v3/b/{JSONBIN_BIN_ID}"
            print(f"Loaded bin ID from config: {JSONBIN_BIN_ID}")
            
        except Exception as e:
            print(f"Error loading config: {e}")


# Load configuration on startup
load_jsonbin_config()


# =========================
# Dashboard
# =========================
@app.route('/')
def home():
    if 'user' not in session:
        return redirect("/login")
    return render_template("index.html")


# =========================
# Login
# =========================
@app.route('/login', methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        print("LOGIN DEBUG:", repr(username), repr(password), dict(request.form))

        if username == "admin" and password == "1234":
            session['user'] = username
            return redirect("/")

        return "Invalid login"

    return render_template("login.html")


# =========================
# Logout
# =========================
@app.route('/logout')
def logout():
    session.clear()
    return redirect("/login")


# =========================
# GET APPLICATIONS
# =========================
@app.route('/api/applications', methods=["GET"])
def get_applications():
    if 'user' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    data = load_data_from_file()
    return jsonify(data["applications"])


# =========================
# ADD APPLICATION
# =========================
@app.route('/api/applications', methods=["POST"])
def add_application():
    if 'user' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    data = load_data_from_file()
    new_app = request.json
    
    # duplicate check
    for appx in data["applications"]:
        if appx["Name"] == new_app["Name"]:
            return jsonify({
                "success": False,
                "message": "Application already exists"
            })
    
    new_application = {
        "Name": new_app["Name"],
        "Version": new_app.get("Version", "1.0"),
        "Description": new_app.get("Description", ""),
        "CreatedAt": datetime.now().strftime("%Y-%m-%d"),
        "Status": "Active",
        "API_KEY": generate_api_key()
    }
    
    data["applications"].append(new_application)
    
    if save_data_to_file(data):
        return jsonify({
            "success": True,
            "API_KEY": new_application["API_KEY"]
        })
    else:
        return jsonify({
            "success": False,
            "message": "Failed to save data to cloud"
        }), 500


# =========================
# DELETE APPLICATION
# =========================
@app.route('/api/applications/<name>', methods=["DELETE"])
def delete_application(name):
    if 'user' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    data = load_data_from_file()
    
    data["applications"] = [a for a in data["applications"] if a["Name"] != name]
    data["users"] = [u for u in data["users"] if u["Application"] != name]
    
    if save_data_to_file(data):
        return jsonify({"success": True})
    else:
        return jsonify({"success": False, "message": "Failed to save data to cloud"}), 500


# =========================
# ADD USER
# =========================
@app.route('/api/users', methods=["POST"])
def add_user():
    if 'user' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    data = load_data_from_file()
    new_user = request.json
    
    # duplicate check SAME APP
    for u in data["users"]:
        if u["Username"] == new_user["Username"] and u["Application"] == new_user["Application"]:
            return jsonify({
                "success": False,
                "message": "User already exists in this application"
            })
    
    user = {
        "Username": new_user["Username"],
        "Password": new_user["Password"],
        "Application": new_user["Application"],
        "HWID": None,
        "Status": "Active",
        "CreatedAt": datetime.now().strftime("%Y-%m-%d"),
        "Expiry": new_user.get("Expiry")
    }
    
    data["users"].append(user)
    
    if save_data_to_file(data):
        return jsonify({"success": True})
    else:
        return jsonify({"success": False, "message": "Failed to save data to cloud"}), 500


# =========================
# GET USERS
# =========================
@app.route('/api/users', methods=["GET"])
def get_users():
    if 'user' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    data = load_data_from_file()
    return jsonify(data["users"])


# =========================
# AUTH VALIDATE (C# LOGIN)
# =========================
@app.route('/api/auth/validate', methods=["POST"])
def validate():
    request_data = request.json
    
    api_key = request_data.get("api_key")
    username = request_data.get("username")
    password = request_data.get("password")
    hwid = request_data.get("hwid")
    
    data = load_data_from_file()
    
    appx = next((a for a in data["applications"] if a["API_KEY"] == api_key), None)
    
    if not appx:
        return jsonify({"success": False, "message": data["messages"].get("wrong_application", "Invalid API key")})
    
    user = next(
        (u for u in data["users"]
         if u["Username"] == username
         and u["Application"] == appx["Name"]),
        None
    )
    
    if not user:
        return jsonify({"success": False, "message": data["messages"].get("user_not_found", "User not found")})
    
    if user["Password"] != password:
        return jsonify({"success": False, "message": data["messages"].get("wrong_password", "Incorrect password")})
    
    if user["Status"] != "Active":
        return jsonify({"success": False, "message": data["messages"].get("user_paused", "User paused")})
    
    # HWID check
    if user["HWID"] is None:
        user["HWID"] = hwid
        save_data_to_file(data)
    elif user["HWID"] != hwid:
        return jsonify({"success": False, "message": data["messages"].get("hwid_mismatch", "HWID mismatch")})
    
    return jsonify({
        "success": True,
        "message": data["messages"].get("login_success", "Login successful!")
    })


# =========================
# UPDATE USER (pause/unpause + hwid reset)
# =========================
@app.route('/api/users/<username>', methods=["PUT"])
def update_user(username):
    if 'user' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    data = load_data_from_file()
    incoming = request.json
    
    user = next((u for u in data["users"] if u["Username"] == username), None)
    
    if not user:
        return jsonify({"success": False, "message": "User not found"})
    
    # Sirf allowed fields update karo
    if "Status" in incoming:
        user["Status"] = incoming["Status"]
    
    if "HWID" in incoming:
        user["HWID"] = incoming["HWID"]  # None aayega reset ke liye
    
    if "Expiry" in incoming:
        user["Expiry"] = incoming["Expiry"]
    
    if "Password" in incoming and incoming["Password"]:
        user["Password"] = incoming["Password"]
    
    if save_data_to_file(data):
        return jsonify({"success": True, "user": user})
    else:
        return jsonify({"success": False, "message": "Failed to save data to cloud"}), 500


# =========================
# DELETE USER
# =========================
@app.route('/api/users/<username>', methods=["DELETE"])
def delete_user(username):
    if 'user' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    data = load_data_from_file()
    
    original_count = len(data["users"])
    data["users"] = [u for u in data["users"] if u["Username"] != username]
    
    if len(data["users"]) == original_count:
        return jsonify({"success": False, "message": "User not found"})
    
    if save_data_to_file(data):
        return jsonify({"success": True})
    else:
        return jsonify({"success": False, "message": "Failed to save data to cloud"}), 500


@app.route('/api/messages', methods=["GET"])
def get_messages():
    if 'user' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    data = load_data_from_file()
    return jsonify(data["messages"])


# =========================
# SAVE MESSAGES
# =========================
@app.route('/api/messages', methods=["POST"])
def save_messages():
    if 'user' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    data = load_data_from_file()
    incoming = request.json
    
    # Allowed keys — sirf yahi save honge
    allowed_keys = [
        "login_success",
        "wrong_password",
        "wrong_username",
        "user_paused",
        "hwid_mismatch",
        "user_not_found",
        "wrong_application"
    ]
    
    for key in allowed_keys:
        if key in incoming and isinstance(incoming[key], str):
            val = incoming[key].strip()
            data["messages"][key] = val  # empty ho toh bhi save karo (reset ke liye)
    
    if save_data_to_file(data):
        return jsonify({
            "success": True,
            "message": "Messages saved successfully",
            "messages": data["messages"]
        })
    else:
        return jsonify({
            "success": False,
            "message": "Failed to save data to cloud"
        }), 500


# =========================
# Health check endpoint to verify JSONBin connection
# =========================
@app.route('/api/health', methods=["GET"])
def health_check():
    if 'user' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    try:
        response = requests.get(JSONBIN_API_URL, headers=JSONBIN_HEADERS)
        
        if response.status_code == 200:
            return jsonify({
                "success": True,
                "message": "Connected to JSONBin successfully",
                "bin_id": JSONBIN_BIN_ID
            })
        else:
            return jsonify({
                "success": False,
                "message": f"JSONBin connection failed: {response.status_code}"
            }), 500
            
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Error connecting to JSONBin: {str(e)}"
        }), 500


# =========================
# RUN SERVER
# =========================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
