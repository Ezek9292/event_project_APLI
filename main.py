from fastapi import FastAPI
import cloudinary
from routes.events import event_router
from routes.users import users_router

# confifigure cloudinary
cloudinary.config(
    cloud_name = "dyhqmkyfc",
    api_key = "617624249245792",
    api_secret = "cAhgM5MehvpHZu6wgW23h63n9WM"
)

app = FastAPI()  # These 2 lines gives you a running server


@app.get("/")
def get_home():
    return {"Message": "You are on the home page"}

# include routers
app.include_router(event_router)

app.include_router(users_router)

