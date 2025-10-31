import uvicorn
from fastapi import FastAPI
from db.conn import init_db
from contextlib import asynccontextmanager
from controllers.user_controller import user_router
from controllers.booking_controller import booking_router
from controllers.movie_controller import movie_router
from controllers.show_controller import show_router
from controllers.screen_controller import screen_router
from controllers.theatre_controller import theatre_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    print("Connected to db sucessfully !")
    yield

app = FastAPI(lifespan=lifespan)

@app.get("/")
async def root():
    return {"message": "Hello World"}

app.include_router(user_router)
app.include_router(booking_router)
app.include_router(movie_router)
app.include_router(show_router)
app.include_router(screen_router)
app.include_router(theatre_router)

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)