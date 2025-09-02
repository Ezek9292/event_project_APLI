from fastapi import FastAPI
from db import events_collection
from pydantic import BaseModel

class EventModel(BaseModel):
    title: str
    description: str

app = FastAPI()  #These 2 lines gives you a running server

@app.get("/")

def get_home():
    return{"Message": "You sre on the home page"}


# events endpoints

@app.get("/events")
def get_events():

    # get all events from database
    events = events_collection.find().to_list()
    return {"data": events}


@app.post("/events")
def post_event(event: EventModel):
    # Insert input to database
    events_collection.insert_one(event.model_dump())
    # return response
    return {"message": "Event added successfully"}


@app.get("/events/{event_id}")
def get_event_by_id(event_id):
    # get event from database by id
    event = events_collection.find_one({"_id": event_id})
    return {
        "data": {"id": event}
    }