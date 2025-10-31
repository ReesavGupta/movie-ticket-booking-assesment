from beanie import init_beanie
from pymongo import AsyncMongoClient
from models.models import *

async def init_db():
    try:
        client = AsyncMongoClient("mongodb://localhost:27017")
        db = client.get_database(name="reesav")
        if db is None:
            raise Exception("Database not found")
        await init_beanie(database=db, document_models=[Users, Seat, Movie, Show, Booking, Screen, Theatre])
    
    except Exception as e:
        print("Something went wrong while connecting to the db :(:", str(e))
        print("Exiting the system...")
        exit(0)