from fastapi import FastAPI
import cloudinary
from routes.events import event_router
from routes.users import users_router
from dotenv import load_dotenv
import os



load_dotenv()
# confifigure cloudinary
cloudinary.config(
    cloud_name = os.getenv("CLOUDINARY_CLOUD_NAME"),
    api_key = os.getenv("CLOUDINARY_API_KEY"),
    api_secret = os.getenv("CLOUDINARY_API_SECRET")
)

app = FastAPI(
    title= "Event Manager App"
)  # These 2 lines gives you a running server


@app.get("/")
def get_home():
    return {"Message": "You are on the home page"}

# include routers
app.include_router(event_router)

app.include_router(users_router)

