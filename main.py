from fastapi import FastAPI, Form,File, UploadFile, HTTPException, status
from db import events_collection
from pydantic import BaseModel
from bson.objectid import ObjectId
from utils import replace_mongo_id
from typing import Annotated
import cloudinary
import cloudinary.uploader

# confifigure cloudinary
cloudinary.config(
    cloud_name = "dyhqmkyfc",
    api_key = "617624249245792",
    api_secret = "cAhgM5MehvpHZu6wgW23h63n9WM"
)


class EventModel(BaseModel):
    title: str
    description: str


app = FastAPI()  # These 2 lines gives you a running server


@app.get("/")
def get_home():
    return {"Message": "You are on the home page"}


# events endpoints


@app.get("/events")
def get_events(title="", description="", limit = 10, skip = 0):
    # get all events from database
    events = events_collection.find(
        filter={
            "$or": [
                {"title": {"$regex": title, "$options": "i"}},
                {"description": {"$regex": description, "$options": "i"}},
            ]
        },
        limit = int(limit), 
        skip = int(skip)

        
    ).to_list()
    # return response
    return {"data": list(map(replace_mongo_id, events))}


@app.post("/events")
def post_event(
    Title: Annotated[str, Form()], 
    Description: Annotated[str, Form()], 
    Flyer:Annotated[UploadFile, File()]):
    # upload flyer to cloudinary to get a url
    upload_result = cloudinary.uploader.upload(Flyer.file)
    print(upload_result)
    # Insert input to database
    events_collection.insert_one({
        "title": Title,
        "Description": Description,
        "flyer": upload_result["secure_url"]
    })
    # return response
    return {"message": "Event added successfully"}


@app.get("/events/{event_id}")
def get_event_by_id(event_id):
    # check if 
    if not ObjectId.is_valid(event_id):
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "invalid mongo id received")
    # get event from database by id
    event = events_collection.find_one({"_id": ObjectId(event_id)})
    return {"data": {"id": replace_mongo_id(event)}}


@app.put("/event/{event_id}")
def replace_event(
    event_id,
    Title: Annotated[str, Form()],
    Description: Annotated[str, Form()],
    flyer: Annotated[UploadFile, File()]):
    # check if event_id is valid
    if not ObjectId.is_valid(event_id):
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "invalid mongo id received")
    # upload flyer to cloudinary to get url
    uploald_result = cloudinary.uploader.upload(flyer.file)
    # replace event in database
    events_collection.replace_one(
        filter={"_id":ObjectId(event_id)},
        replacement={
        "title": Title,
        "Description": Description,
        "flyer":uploald_result["secure_url"]
        })
    # return response
    return{"message": "Event replaced successfully"}

@app.delete("/events/{event_id}")
def delete_event(event_id):
    # check if the id is valid
    if not ObjectId.is_valid(event_id):
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "Invalid mongo id received")
    # delete event from database
    events_collection.delete_one(filter={"_id": ObjectId(event_id)})
    # return response
    return{"message": "Event deleted successfully"}
