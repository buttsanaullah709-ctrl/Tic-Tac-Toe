import os
import requests
from dotenv import load_dotenv

load_dotenv()

FIREBASE_WEB_API_KEY = os.getenv("FIREBASE_WEB_API_KEY")
FIREBASE_PROJECT_ID = os.getenv("FIREBASE_PROJECT_ID")

class FirebaseAuthError(Exception):
    """Exception raised for Firebase Auth errors."""
    pass

class FirebaseClient:
    """Handles communication with Firebase Auth and Firestore REST APIs."""

    def __init__(self):
        self.api_key = FIREBASE_WEB_API_KEY
        self.project_id = FIREBASE_PROJECT_ID
        self.auth_base_url = "https://identitytoolkit.googleapis.com/v1/accounts:"
        self.firestore_base_url = f"https://firestore.googleapis.com/v1/projects/{self.project_id}/databases/(default)/documents"

    def sign_up_with_email_and_password(self, email, password):
        """Creates a new user and sends an email verification link."""
        if not self.api_key:
            raise FirebaseAuthError("Firebase API Key is missing. Check your .env file.")

        payload = {
            "email": email,
            "password": password,
            "returnSecureToken": True
        }
        url = f"{self.auth_base_url}signUp?key={self.api_key}"
        response = requests.post(url, json=payload)
        data = response.json()

        if "error" in data:
            raise FirebaseAuthError(data["error"]["message"])

        id_token = data["idToken"]
        self.send_email_verification(id_token)
        return data

    def sign_in_with_email_and_password(self, email, password):
        """Signs in the user and checks if their email is verified."""
        if not self.api_key:
            raise FirebaseAuthError("Firebase API Key is missing. Check your .env file.")

        payload = {
            "email": email,
            "password": password,
            "returnSecureToken": True
        }
        url = f"{self.auth_base_url}signInWithPassword?key={self.api_key}"
        response = requests.post(url, json=payload)
        data = response.json()

        if "error" in data:
            raise FirebaseAuthError(data["error"]["message"])

        id_token = data["idToken"]
        
        # Check if email is verified
        if not self.is_email_verified(id_token):
            raise FirebaseAuthError("EMAIL_NOT_VERIFIED")

        return data

    def send_email_verification(self, id_token):
        """Sends a verification email to the user."""
        payload = {
            "requestType": "VERIFY_EMAIL",
            "idToken": id_token
        }
        url = f"{self.auth_base_url}sendOobCode?key={self.api_key}"
        response = requests.post(url, json=payload)
        data = response.json()
        if "error" in data:
            raise FirebaseAuthError(data["error"]["message"])

    def is_email_verified(self, id_token):
        """Checks if the user's email has been verified."""
        payload = {
            "idToken": id_token
        }
        url = f"{self.auth_base_url}lookup?key={self.api_key}"
        response = requests.post(url, json=payload)
        data = response.json()
        if "error" in data:
            raise FirebaseAuthError(data["error"]["message"])
            
        users = data.get("users", [])
        if users:
            return users[0].get("emailVerified", False)
        return False

    def send_password_reset_email(self, email):
        """Sends a password reset email to the user."""
        if not self.api_key:
            raise FirebaseAuthError("Firebase API Key is missing. Check your .env file.")

        payload = {
            "requestType": "PASSWORD_RESET",
            "email": email
        }
        url = f"{self.auth_base_url}sendOobCode?key={self.api_key}"
        response = requests.post(url, json=payload)
        data = response.json()
        if "error" in data:
            raise FirebaseAuthError(data["error"]["message"])
        return data

    def update_firestore_stats(self, id_token, user_id, stats_data):
        """Updates user statistics in Firestore."""
        if not self.project_id:
            return False # Fail gracefully if not configured

        url = f"{self.firestore_base_url}/users/{user_id}"
        
        # Firestore REST API requires specific typing
        fields = {}
        for key, value in stats_data.items():
            if isinstance(value, int):
                fields[key] = {"integerValue": str(value)}
            elif isinstance(value, str):
                fields[key] = {"stringValue": value}
            else:
                fields[key] = {"stringValue": str(value)}
                
        payload = {
            "fields": fields
        }

        # Add auth header
        headers = {
            "Authorization": f"Bearer {id_token}"
        }

        response = requests.patch(url, headers=headers, json=payload)
        if response.status_code == 200:
            return True
        return False

    def get_firestore_stats(self, id_token, user_id):
        """Fetches user statistics from Firestore."""
        if not self.project_id:
            return {}
            
        url = f"{self.firestore_base_url}/users/{user_id}"
        headers = {
            "Authorization": f"Bearer {id_token}"
        }
        
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            data = response.json()
            fields = data.get("fields", {})
            
            # Parse Firestore types back to Python types
            stats = {}
            for key, val_dict in fields.items():
                if "integerValue" in val_dict:
                    stats[key] = int(val_dict["integerValue"])
                elif "stringValue" in val_dict:
                    stats[key] = val_dict["stringValue"]
            return stats
        return {}
