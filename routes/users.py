from fastapi import APIRouter, Form,HTTPException, status
from typing import Annotated
from pydantic import EmailStr
from db import users_collection
import bcrypt
import jwt
import os
from enum import Enum
from datetime import datetime, timezone, timedelta
# from routes.hass_pwd import get_password_hash, verify_password

# create users router
users_router = APIRouter()


class user_role(str, Enum):
    ADMIN = "admin"
    HOST = "host"
    GUEST = "guest"

# Define endpoint
@users_router.post("/users/register", tags=["Authentications"])
def register_users(
    username:Annotated[str, Form()],
    email:Annotated[EmailStr, Form()],
    password:Annotated[str, Form(min_length=8)],
    role: Annotated[user_role, Form()] = user_role.GUEST):
    
    # Ensure user does not exist
    user_count = users_collection.count_documents(filter={"email":email})
    if user_count > 0:
        raise HTTPException(status.HTTP_409_CONFLICT, "User already exist!")
    # Hash user password
    hashed_password = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
    # save user to database
    users_collection.insert_one({
        "username": username,
        "email": email,
        "password": hashed_password,
        "role": role,
    })
    # return response
    return{"message": "User registered successfully!"}


@users_router.post("/users/login", tags=["Authentications"])
def login_user(
    email:Annotated[EmailStr, Form()],
    password:Annotated[str, Form(min_length=8)]):
# ensure user exist
    user = users_collection.find_one(filter={"email": email})
    if not user:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "User does not exist")
# Compare their password
    correct_password = bcrypt.checkpw(password.encode(), user["password"])
    if not correct_password:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "You're not the one")
# generate an access token for them
    enconded_jwt = jwt.encode({
        "id": str(user["_id"]),
        "exp": datetime.now(tz = timezone.utc) + timedelta(days=365)
        }, os.getenv("JWT_SECRET_KEY"), "HS256")
# Return response
    return{
        "message": "User logged in successfully",
        "access_token": enconded_jwt
    }