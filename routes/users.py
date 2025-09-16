from fastapi import APIRouter, Form,HTTPException, status
from typing import Annotated
from pydantic import EmailStr
from db import users_collection
import bcrypt
import jwt
import os

# create users router
users_router = APIRouter()

# Define endpoint
@users_router.post("/users/register", tags=["Authentications"])
def register_users(
    username:Annotated[str, Form()],
    email:Annotated[EmailStr, Form()],
    password:Annotated[str, Form(min_length=8)]):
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
        "password": hashed_password
    })
    # return response
    return{"message": "User registered successfully!"}

# @users_router.post("/users/login", tags=["Authentications"])
# def login_user(
#     email: Annotated[EmailStr, Form()],
#     password: Annotated[str, Form(min_length=8)]):
#     # find user records
#     user_in_db = users_collection.find_one(filter={"email": email})
#     if not user_in_db :
#         raise HTTPException(status.HTTP_404_NOT_FOUND, detail="email or password not found")
#     correct_password = bcrypt.checkpw(password.encode("utf-8"), user_in_db["password"].encode("utf-8"))
#     if not correct_password:
#         raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="incorrect password or email")
#     return{"message": "User login "}

@users_router.post("/users/login", tags=["Authentications"])
def login_user(
    username:Annotated[str, Form()],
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
    enconded_jwt = jwt.encode({"id": str(user["_id"])}, os.getenv("JWT_SECRET_KEY"), "HS256")
# Return response
    return{
        "message": "User logged in successfully",
        "access_token": enconded_jwt
    }