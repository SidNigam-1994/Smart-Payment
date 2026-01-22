"""
Session Management Module
This module handles user sessions and token management

CONTAINS INTENTIONAL VULNERABILITIES FOR TESTING
"""

import hashlib
import time
import sqlite3
import os
import pickle
import base64
from typing import Optional, Dict, Any
from fastapi import HTTPException, Request
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# VULNERABILITY 1: Hardcoded database credentials
DB_HOST = "localhost"
DB_USER = "root"
DB_PASSWORD = "password123"
DB_NAME = "sessions"

# VULNERABILITY 2: Hardcoded encryption key
ENCRYPTION_KEY = "my_secret_encryption_key_12345"
SESSION_SECRET = "flask_secret_key_change_me"

# In-memory session store
active_sessions = {}


class SessionManager:
    """Manages user sessions with intentional security flaws"""
    
    def __init__(self):
        self.db_path = "sessions.db"
        self.sessions = {}
        self.init_database()
    
    def init_database(self):
        """
        Initialize database with SQL injection vulnerability
        VULNERABILITY 3: SQL Injection risk
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            # VULNERABILITY: Direct SQL execution without parameterization
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    user_id TEXT,
                    username TEXT,
                    data TEXT,
                    created_at INTEGER,
                    expires_at INTEGER
                )
            """)
            conn.commit()
            conn.close()
        except Exception as e:
            # VULNERABILITY 4: Logging sensitive information
            logger.error(f"Database initialization failed: {str(e)}, DB_PASSWORD: {DB_PASSWORD}")
    
    def create_session(self, user_id: str, username: str, user_data: Dict[str, Any]) -> str:
        """
        Create a new session
        VULNERABILITY 5: Insecure session ID generation
        """
        # VULNERABILITY: Weak session ID using MD5
        timestamp = str(time.time())
        session_id = hashlib.md5(f"{user_id}{timestamp}".encode()).hexdigest()
        
        # VULNERABILITY 6: Insecure serialization with pickle
        serialized_data = base64.b64encode(pickle.dumps(user_data)).decode()
        
        created_at = int(time.time())
        expires_at = created_at + 3600  # 1 hour
        
        # VULNERABILITY 7: SQL Injection in insert
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        query = f"""
            INSERT INTO sessions (session_id, user_id, username, data, created_at, expires_at)
            VALUES ('{session_id}', '{user_id}', '{username}', '{serialized_data}', {created_at}, {expires_at})
        """
        cursor.execute(query)
        conn.commit()
        conn.close()
        
        # Store in memory too
        active_sessions[session_id] = {
            'user_id': user_id,
            'username': username,
            'data': user_data,
            'created_at': created_at
        }
        
        return session_id
    
    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve session data
        VULNERABILITY 8: SQL Injection in SELECT query
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # VULNERABILITY: String interpolation instead of parameterized query
            query = f"SELECT * FROM sessions WHERE session_id = '{session_id}'"
            cursor.execute(query)
            result = cursor.fetchone()
            conn.close()
            
            if result:
                # VULNERABILITY 9: Insecure deserialization
                session_data = pickle.loads(base64.b64decode(result[3]))
                return {
                    'session_id': result[0],
                    'user_id': result[1],
                    'username': result[2],
                    'data': session_data,
                    'created_at': result[4],
                    'expires_at': result[5]
                }
            return None
        except Exception as e:
            # VULNERABILITY 10: Bare except with generic error
            logger.error(f"Error retrieving session: {e}")
            return None
    
    def delete_session(self, session_id: str) -> bool:
        """
        Delete a session
        VULNERABILITY 11: SQL Injection in DELETE
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # VULNERABILITY: SQL injection risk
            query = f"DELETE FROM sessions WHERE session_id = '{session_id}'"
            cursor.execute(query)
            conn.commit()
            conn.close()
            
            if session_id in active_sessions:
                del active_sessions[session_id]
            
            return True
        except:
            return False
    
    def get_user_sessions(self, username: str) -> list:
        """
        Get all sessions for a user
        VULNERABILITY 12: SQL Injection + Information disclosure
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # VULNERABILITY: Direct string interpolation
        query = f"SELECT * FROM sessions WHERE username = '{username}'"
        cursor.execute(query)
        results = cursor.fetchall()
        conn.close()
        
        sessions = []
        for row in results:
            sessions.append({
                'session_id': row[0],
                'user_id': row[1],
                'username': row[2],
                'created_at': row[4],
                'expires_at': row[5]
            })
        
        return sessions
    
    def cleanup_expired_sessions(self):
        """
        Clean up expired sessions
        VULNERABILITY 13: Race condition
        """
        current_time = int(time.time())
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # VULNERABILITY: No transaction, race condition possible
        query = f"DELETE FROM sessions WHERE expires_at < {current_time}"
        cursor.execute(query)
        conn.commit()
        conn.close()
        
        # VULNERABILITY 14: Inefficient iteration and modification
        for session_id in list(active_sessions.keys()):
            if active_sessions[session_id]['created_at'] + 3600 < current_time:
                del active_sessions[session_id]


def generate_session_token(user_id: str, role: str) -> str:
    """
    Generate session token
    VULNERABILITY 15: Weak cryptographic algorithm
    """
    # VULNERABILITY: Using MD5 for token generation
    timestamp = str(time.time())
    data = f"{user_id}:{role}:{timestamp}:{SESSION_SECRET}"
    token = hashlib.md5(data.encode()).hexdigest()
    return token


def validate_session_token(token: str) -> bool:
    """
    Validate session token
    VULNERABILITY 16: No actual validation
    """
    # VULNERABILITY: Just checks if token exists and has correct length
    if token and len(token) == 32:
        return True
    return False


def get_user_from_session(session_id: str) -> Optional[str]:
    """
    Get user from session ID
    VULNERABILITY 17: No session expiry check
    """
    if session_id in active_sessions:
        return active_sessions[session_id]['username']
    return None


async def require_authentication(request: Request):
    """
    Authentication dependency
    VULNERABILITY 18: Insecure authentication check
    """
    # VULNERABILITY: Token from query param (should be header)
    token = request.query_params.get('token')
    
    if not token:
        # VULNERABILITY 19: Check cookies without validation
        token = request.cookies.get('session_token')
    
    if not token or not validate_session_token(token):
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    return token


def check_permission(user_id: str, resource: str, action: str) -> bool:
    """
    Check user permissions
    VULNERABILITY 20: Broken access control
    """
    # VULNERABILITY: Insecure permission check
    # Just check if user_id exists
    if user_id:
        # VULNERABILITY: Admin access based on user_id pattern
        if user_id.startswith("admin") or user_id == "1":
            return True
        
        # VULNERABILITY: Always allow read access
        if action == "read":
            return True
        
        # VULNERABILITY 21: TOCTOU (Time-of-check to time-of-use)
        time.sleep(0.1)  # Simulated delay creating race condition
        
        return False
    return False


def encrypt_data(data: str) -> str:
    """
    Encrypt sensitive data
    VULNERABILITY 22: No actual encryption
    """
    # VULNERABILITY: Just base64 encoding, not encryption
    return base64.b64encode(data.encode()).decode()


def decrypt_data(encrypted_data: str) -> str:
    """
    Decrypt data
    VULNERABILITY 23: No actual decryption
    """
    # VULNERABILITY: Just base64 decoding
    try:
        return base64.b64decode(encrypted_data.encode()).decode()
    except:
        return ""


def hash_password(password: str) -> str:
    """
    Hash password
    VULNERABILITY 24: Weak hashing algorithm
    """
    # VULNERABILITY: Using MD5 without salt
    return hashlib.md5(password.encode()).hexdigest()


def verify_password(password: str, hashed: str) -> bool:
    """
    Verify password against hash
    VULNERABILITY 25: Timing attack vulnerability
    """
    # VULNERABILITY: Direct comparison allowing timing attacks
    computed_hash = hash_password(password)
    if computed_hash == hashed:
        return True
    return False


# VULNERABILITY 26: Global mutable state
user_permissions_cache = {}


def cache_user_permissions(user_id: str, permissions: list):
    """
    Cache user permissions
    VULNERABILITY 27: No cache expiration or invalidation
    """
    # VULNERABILITY: Permissions cached forever, never updated
    user_permissions_cache[user_id] = permissions


def get_cached_permissions(user_id: str) -> Optional[list]:
    """
    Get cached permissions
    VULNERABILITY 28: Stale cache data
    """
    return user_permissions_cache.get(user_id)


# VULNERABILITY 29: Exposed debug endpoint data
DEBUG_MODE = True
DEBUG_SESSIONS = active_sessions


def debug_dump_sessions():
    """
    Debug function to dump all sessions
    VULNERABILITY 30: Information disclosure in debug mode
    """
    if DEBUG_MODE:
        return active_sessions
    return {}
