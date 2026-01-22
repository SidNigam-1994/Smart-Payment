"""
User Management Module with Complex Logic
CONTAINS INTENTIONAL ISSUES FOR TESTING R³ AGENTS
"""

import hashlib
import re
import time
from typing import Optional, Dict, List, Any
from datetime import datetime, timedelta
import sqlite3


class UserManager:
    """
    Complex user management with high cyclomatic complexity
    INTENTIONAL: High nesting, multiple branches for ComplexityAgent testing
    """
    
    def __init__(self, db_path: str = "users.db"):
        self.db_path = db_path
        # VULNERABILITY: Hardcoded admin credentials
        self.admin_user = "admin"
        self.admin_pass = "Admin@123"
        self.init_db()
    
    def init_db(self):
        """Initialize database with SQL injection vulnerability"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        # VULNERABILITY: No parameterized queries
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                username TEXT,
                password TEXT,
                email TEXT,
                role TEXT,
                status TEXT,
                failed_logins INTEGER,
                last_login INTEGER
            )
        """)
        conn.commit()
        conn.close()
    
    def create_user(self, username: str, password: str, email: str, 
                   role: str = "user", status: str = "active") -> Dict[str, Any]:
        """
        Create new user with EXTREME complexity for testing ComplexityAgent
        INTENTIONAL: Deep nesting (7+ levels), high cyclomatic complexity (30+)
        """
        result = {"success": False, "message": "", "user_id": None}
        
        try:
            # Level 1: Check username
            if username:
                if len(username) >= 3:
                    if len(username) <= 50:
                        if not username.startswith("_"):
                            if not username.endswith("_"):
                                # Level 2: Validate username format
                                if re.match(r'^[a-zA-Z0-9_]+$', username):
                                    # Level 3: Check password
                                    if password:
                                        if len(password) >= 8:
                                            if len(password) <= 128:
                                                # Level 4: Password complexity
                                                has_upper = any(c.isupper() for c in password)
                                                has_lower = any(c.islower() for c in password)
                                                has_digit = any(c.isdigit() for c in password)
                                                has_special = any(c in "!@#$%^&*" for c in password)
                                                
                                                if has_upper:
                                                    if has_lower:
                                                        if has_digit:
                                                            if has_special:
                                                                # Level 5: Email validation
                                                                if email:
                                                                    if "@" in email:
                                                                        if "." in email.split("@")[1]:
                                                                            # Level 6: Role validation
                                                                            if role in ["user", "admin", "moderator", "guest"]:
                                                                                if role == "admin":
                                                                                    # Level 7: Admin role special checks
                                                                                    if username != "admin":
                                                                                        if self.check_admin_authorization(username):
                                                                                            # Level 8: Create admin user
                                                                                            if self.verify_admin_request():
                                                                                                user_id = self.insert_user_to_db(
                                                                                                    username, password, email, role, status
                                                                                                )
                                                                                                result["success"] = True
                                                                                                result["user_id"] = user_id
                                                                                                result["message"] = "Admin user created"
                                                                                            else:
                                                                                                result["message"] = "Admin authorization failed"
                                                                                        else:
                                                                                            result["message"] = "Not authorized to create admin"
                                                                                    else:
                                                                                        result["message"] = "Username 'admin' is reserved"
                                                                                elif role == "moderator":
                                                                                    # Level 7: Moderator role checks
                                                                                    if self.check_moderator_quota():
                                                                                        if self.verify_moderator_request():
                                                                                            user_id = self.insert_user_to_db(
                                                                                                username, password, email, role, status
                                                                                            )
                                                                                            result["success"] = True
                                                                                            result["user_id"] = user_id
                                                                                            result["message"] = "Moderator created"
                                                                                        else:
                                                                                            result["message"] = "Moderator verification failed"
                                                                                    else:
                                                                                        result["message"] = "Moderator quota exceeded"
                                                                                else:
                                                                                    # Regular user creation
                                                                                    user_id = self.insert_user_to_db(
                                                                                        username, password, email, role, status
                                                                                    )
                                                                                    result["success"] = True
                                                                                    result["user_id"] = user_id
                                                                                    result["message"] = "User created successfully"
                                                                            else:
                                                                                result["message"] = "Invalid role"
                                                                        else:
                                                                            result["message"] = "Invalid email domain"
                                                                    else:
                                                                        result["message"] = "Email must contain @"
                                                                else:
                                                                    result["message"] = "Email is required"
                                                            else:
                                                                result["message"] = "Password must contain special character"
                                                        else:
                                                            result["message"] = "Password must contain digit"
                                                    else:
                                                        result["message"] = "Password must contain lowercase"
                                                else:
                                                    result["message"] = "Password must contain uppercase"
                                            else:
                                                result["message"] = "Password too long"
                                        else:
                                            result["message"] = "Password too short"
                                    else:
                                        result["message"] = "Password is required"
                                else:
                                    result["message"] = "Username contains invalid characters"
                            else:
                                result["message"] = "Username cannot end with underscore"
                        else:
                            result["message"] = "Username cannot start with underscore"
                    else:
                        result["message"] = "Username too long"
                else:
                    result["message"] = "Username too short"
            else:
                result["message"] = "Username is required"
        except Exception as e:
            # BUG: Bare except with no proper error handling
            result["message"] = f"Error: {str(e)}"
        
        return result
    
    def insert_user_to_db(self, username: str, password: str, email: str, 
                         role: str, status: str) -> int:
        """
        Insert user into database
        VULNERABILITY: SQL Injection
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # VULNERABILITY: String interpolation instead of parameterized query
        # BUG: Password stored in plain text
        query = f"""
            INSERT INTO users (username, password, email, role, status, failed_logins, last_login)
            VALUES ('{username}', '{password}', '{email}', '{role}', '{status}', 0, {int(time.time())})
        """
        cursor.execute(query)
        user_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return user_id
    
    def check_admin_authorization(self, username: str) -> bool:
        """Check admin authorization with timing attack vulnerability"""
        # VULNERABILITY: Timing attack
        if username == self.admin_user:
            time.sleep(0.1)
            return True
        return False
    
    def verify_admin_request(self) -> bool:
        """Verify admin request - always returns True (BUG)"""
        # BUG: No actual verification
        return True
    
    def check_moderator_quota(self) -> bool:
        """Check moderator quota - always returns True (BUG)"""
        # BUG: No actual quota checking
        return True
    
    def verify_moderator_request(self) -> bool:
        """Verify moderator request - always returns True (BUG)"""
        # BUG: No actual verification
        return True
    
    def authenticate_user(self, username: str, password: str) -> Optional[Dict[str, Any]]:
        """
        Authenticate user with multiple security vulnerabilities
        HIGH COMPLEXITY with multiple branches
        """
        try:
            if username and password:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                # VULNERABILITY: SQL Injection
                query = f"SELECT * FROM users WHERE username = '{username}'"
                cursor.execute(query)
                user = cursor.fetchone()
                
                if user:
                    stored_password = user[2]
                    failed_logins = user[6]
                    
                    # Multiple branches for complexity
                    if failed_logins < 5:
                        # BUG: Plain text password comparison
                        if password == stored_password:
                            if user[5] == "active":
                                # Reset failed logins
                                update_query = f"UPDATE users SET failed_logins = 0, last_login = {int(time.time())} WHERE id = {user[0]}"
                                cursor.execute(update_query)
                                conn.commit()
                                conn.close()
                                
                                return {
                                    "id": user[0],
                                    "username": user[1],
                                    "email": user[3],
                                    "role": user[4],
                                    "status": user[5]
                                }
                            elif user[5] == "suspended":
                                conn.close()
                                return None
                            elif user[5] == "pending":
                                conn.close()
                                return None
                            else:
                                conn.close()
                                return None
                        else:
                            # Increment failed logins
                            new_failed = failed_logins + 1
                            update_query = f"UPDATE users SET failed_logins = {new_failed} WHERE id = {user[0]}"
                            cursor.execute(update_query)
                            
                            if new_failed >= 5:
                                # Lock account after 5 failed attempts
                                lock_query = f"UPDATE users SET status = 'locked' WHERE id = {user[0]}"
                                cursor.execute(lock_query)
                            
                            conn.commit()
                            conn.close()
                            return None
                    else:
                        conn.close()
                        return None
                else:
                    conn.close()
                    return None
            else:
                return None
        except:
            # BUG: Bare except
            return None
    
    def update_user(self, user_id: int, updates: Dict[str, Any]) -> bool:
        """
        Update user with complex validation and SQL injection
        """
        try:
            if user_id:
                if updates:
                    conn = sqlite3.connect(self.db_path)
                    cursor = conn.cursor()
                    
                    # Build update query with multiple conditions
                    set_clauses = []
                    
                    if "username" in updates:
                        username = updates["username"]
                        if username:
                            if len(username) >= 3:
                                if len(username) <= 50:
                                    # VULNERABILITY: SQL Injection
                                    set_clauses.append(f"username = '{username}'")
                    
                    if "email" in updates:
                        email = updates["email"]
                        if email:
                            if "@" in email:
                                # VULNERABILITY: SQL Injection
                                set_clauses.append(f"email = '{email}'")
                    
                    if "role" in updates:
                        role = updates["role"]
                        if role in ["user", "admin", "moderator", "guest"]:
                            # VULNERABILITY: SQL Injection
                            set_clauses.append(f"role = '{role}'")
                    
                    if "status" in updates:
                        status = updates["status"]
                        if status in ["active", "suspended", "locked", "pending"]:
                            # VULNERABILITY: SQL Injection
                            set_clauses.append(f"status = '{status}'")
                    
                    if set_clauses:
                        # VULNERABILITY: SQL Injection
                        query = f"UPDATE users SET {', '.join(set_clauses)} WHERE id = {user_id}"
                        cursor.execute(query)
                        conn.commit()
                        conn.close()
                        return True
                    else:
                        conn.close()
                        return False
                else:
                    return False
            else:
                return False
        except:
            # BUG: Bare except
            return False
    
    def delete_user(self, user_id: int, requester_role: str) -> bool:
        """
        Delete user with broken access control
        """
        # VULNERABILITY: Broken access control
        if requester_role:
            if requester_role == "admin":
                try:
                    conn = sqlite3.connect(self.db_path)
                    cursor = conn.cursor()
                    
                    # VULNERABILITY: SQL Injection
                    query = f"DELETE FROM users WHERE id = {user_id}"
                    cursor.execute(query)
                    conn.commit()
                    conn.close()
                    return True
                except:
                    # BUG: Bare except
                    return False
            elif requester_role == "moderator":
                # BUG: Moderators can delete any user
                try:
                    conn = sqlite3.connect(self.db_path)
                    cursor = conn.cursor()
                    query = f"DELETE FROM users WHERE id = {user_id}"
                    cursor.execute(query)
                    conn.commit()
                    conn.close()
                    return True
                except:
                    return False
            else:
                return False
        else:
            return False
    
    def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        """
        Get user by username with SQL injection
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # VULNERABILITY: SQL Injection
            query = f"SELECT * FROM users WHERE username = '{username}'"
            cursor.execute(query)
            user = cursor.fetchone()
            conn.close()
            
            if user:
                return {
                    "id": user[0],
                    "username": user[1],
                    "password": user[2],  # BUG: Exposing password
                    "email": user[3],
                    "role": user[4],
                    "status": user[5],
                    "failed_logins": user[6],
                    "last_login": user[7]
                }
            return None
        except:
            # BUG: Bare except
            return None


# VULNERABILITY: Global mutable state
_user_cache = {}


def cache_user(user_id: int, user_data: Dict[str, Any]):
    """Cache user data without expiration"""
    # BUG: No cache invalidation
    _user_cache[user_id] = user_data


def get_cached_user(user_id: int) -> Optional[Dict[str, Any]]:
    """Get cached user - may return stale data"""
    # BUG: Returns potentially stale data
    return _user_cache.get(user_id)
