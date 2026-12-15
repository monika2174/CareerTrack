
import re

import psycopg2
from psycopg2.extras import RealDictCursor

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, field_validator

from database import get_db_connection
from auth import (
    hash_password,
    verify_password,
    create_access_token
)


router = APIRouter()


# ==============================
# EMAIL VALIDATION HELPER
# ==============================

def validate_email_address(value):
    value = value.strip().lower()

    email_pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

    if not re.match(email_pattern, value):
        raise ValueError("Please enter a valid email address")

    return value


# ==============================
# REGISTER MODEL
# ==============================

class RegisterData(BaseModel):
    full_name: str
    email: str
    password: str

    @field_validator("full_name")
    @classmethod
    def validate_name(cls, value):
        if not value or not value.strip():
            raise ValueError("Full name cannot be empty")
        return value.strip()

    @field_validator("email")
    @classmethod
    def validate_email(cls, value):
        return validate_email_address(value)

    @field_validator("password")
    @classmethod
    def validate_password(cls, value):
        if not value or not value.strip():
            raise ValueError("Password cannot be empty")

        if len(value) < 8:
            raise ValueError(
                "Password must contain at least 8 characters"
            )
        return value


# ==============================
# LOGIN MODEL
# ==============================

class LoginData(BaseModel):
    email: str
    password: str

    @field_validator("email")
    @classmethod
    def validate_email(cls, value):
        return validate_email_address(value)

    @field_validator("password")
    @classmethod
    def validate_password(cls, value):
        if not value:
            raise ValueError("Password cannot be empty")
        return value


# ==============================
# REGISTER API
# ==============================

@router.post("/register")
def register_user(user: RegisterData):

    db = None
    cursor = None

    try:
        db = get_db_connection()
        cursor = db.cursor(cursor_factory=RealDictCursor)

        cursor.execute(
            "SELECT id FROM users WHERE email = %s",
            (user.email,)
        )

        existing_user = cursor.fetchone()

        if existing_user:
            raise HTTPException(
                status_code=409,
                detail="Email is already registered"
            )

        hashed_password = hash_password(user.password)

        query = """
            INSERT INTO users
            (full_name, email, password_hash)
            VALUES (%s, %s, %s)
            RETURNING id
        """

        cursor.execute(
            query,
            (
                user.full_name,
                user.email,
                hashed_password
            )
        )

        new_user = cursor.fetchone()
        db.commit()

        return {
            "message": "Registration successful!",
            "user_id": new_user["id"],
            "full_name": user.full_name,
            "email": user.email
        }

    except HTTPException:
        if db:
            db.rollback()
        raise

    except psycopg2.IntegrityError:
        if db:
            db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Email is already registered"
        )

    except Exception as error:
        if db:
            db.rollback()

        print("Registration error:", error)

        raise HTTPException(
            status_code=500,
            detail="Registration failed. Please try again."
        )

    finally:
        if cursor:
            cursor.close()

        if db and not db.closed:
            db.close()


# ==============================
# LOGIN API
# ==============================

@router.post("/login")
def login_user(user: LoginData):

    db = None
    cursor = None

    try:
        db = get_db_connection()
        cursor = db.cursor(cursor_factory=RealDictCursor)

        cursor.execute(
            """
            SELECT
                id,
                full_name,
                email,
                password_hash
            FROM users
            WHERE email = %s
            """,
            (user.email,)
        )

        existing_user = cursor.fetchone()

        if not existing_user:
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )

        password_valid = verify_password(
            user.password,
            existing_user["password_hash"]
        )

        if not password_valid:
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )

        access_token = create_access_token(
            existing_user["id"],
            existing_user["email"]
        )

        return {
            "message": "Login successful!",
            "access_token": access_token,
            "token_type": "bearer",
            "user": {
                "id": existing_user["id"],
                "full_name": existing_user["full_name"],
                "email": existing_user["email"]
            }
        }

    except HTTPException:
        raise

    except Exception as error:
        print("Login error:", error)

        raise HTTPException(
            status_code=500,
            detail="Login failed. Please try again."
        )

    finally:
        if cursor:
            cursor.close()

        if db and not db.closed:
            db.close()
