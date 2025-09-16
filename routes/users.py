from fastapi import APIRouter, Form,HTTPException, status
from typing import Annotated
from pydantic import EmailStr
from db import users_collection
import bcrypt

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
    hashed_password = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
    # save user to database
    users_collection.insert_one({
        "username": username,
        "email": email,
        "password": hashed_password
    })
    # return response
    return{"message": "User registered successfully!"}
