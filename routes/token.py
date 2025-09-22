# import jwt
# import os
# # from dotenv import load_dotenv


# def sign_jwt(payload:dict):
#     token = jwt.encode(payload, os.getenv("JWT_SECRET_KEY2"), algorithm=os.getenv("JWT_ALGORITHM"))
#     return token


# def decode_jwt(token:str):
#     return jwt.decode(token, os.getenv("JWT_SECRET_KEY2"), algorithms=os.getenv("JWT_ALGORITHM"))

# def create_access_token(data:dict):
#     access_token_expires = 60 * 30      #30 mininutes
    