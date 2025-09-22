from fastapi import Form, File, UploadFile, HTTPException, status, APIRouter, Depends
from db import events_collection
from bson.objectid import ObjectId
from utils import replace_mongo_id
from typing import Annotated
import cloudinary
import cloudinary.uploader
from dependencies.authn import is_authenticated
from dependencies.authz import has_roles

# Create event router
event_router = APIRouter()

# events endpoints


@event_router.get("/events")
def get_events(title="", description="", limit=10, skip=0):
    # get all events from database
    events = events_collection.find(
        filter={
            "$or": [
                {"title": {"$regex": title, "$options": "i"}},
                {"description": {"$regex": description, "$options": "i"}},
            ]
        },
        limit=int(limit),
        skip=int(skip),
    ).to_list()
    # return response
    return {"data": list(map(replace_mongo_id, events))}


@event_router.post("/events", dependencies=[Depends(has_roles(["host", "admin"]))])
def post_event(
    Title: Annotated[str, Form()],
    Description: Annotated[str, Form()],
    Flyer: Annotated[UploadFile, File()],
    user_id: Annotated[str, Depends(is_authenticated)],
):
    # Ensure an event with title and user_id combined does not exist
    event_count = events_collection.count_documents(
        filter={"$and": [{"title": Title}, {"owner":user_id}]}
    )
    if event_count > 0:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Event with {Title} and {user_id} already exist!",
        )
    # upload flyer to cloudinary to get a url
    upload_result = cloudinary.uploader.upload(Flyer.file)
    # Insert input to database
    events_collection.insert_one(
        {
            "title": Title,
            "Description": Description,
            "flyer": upload_result["secure_url"],
            "owner": user_id,
        }
    )
    # return response
    return {"message": "Event added successfully"}


@event_router.get("/events/{event_id}")
def get_event_by_id(event_id):
    # check if
    if not ObjectId.is_valid(event_id):
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_ENTITY, "invalid mongo id received"
        )
    # get event from database by id
    event = events_collection.find_one({"_id": ObjectId(event_id)})
    return {"data": {"id": replace_mongo_id(event)}}


@event_router.put("/event/{event_id}")
def replace_event(
    event_id,
    Title: Annotated[str, Form()],
    Description: Annotated[str, Form()],
    flyer: Annotated[UploadFile, File()],
):
    # check if event_id is valid
    if not ObjectId.is_valid(event_id):
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_ENTITY, "invalid mongo id received"
        )
    # upload flyer to cloudinary to get url
    uploald_result = cloudinary.uploader.upload(flyer.file)
    # replace event in database
    events_collection.replace_one(
        filter={"_id": ObjectId(event_id)},
        replacement={
            "title": Title,
            "Description": Description,
            "": uploald_result["secure_url"],
        },
    )
    # return response
    return {"message": "Event replaced successfully"}


@event_router.delete("/events/{event_id}")
def delete_event(event_id, user_id: Annotated[str, Depends(is_authenticated)]):
    # check if the id is valid
    if not ObjectId.is_valid(event_id):
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_ENTITY, "Invalid mongo id received"
        )
    # delete event from database
    events_collection.delete_one(filter={"_id": ObjectId(event_id)})
    # return response
    return {"message": "Event deleted successfully"}
