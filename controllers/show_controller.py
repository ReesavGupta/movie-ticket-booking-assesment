import datetime
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from auth.dependencies import require_roles
from models.models import Movie, Screen, Seat, Show, Users, UserRole

show_router = APIRouter(prefix="/show", tags=["Show"])

class CreateShowRequest(BaseModel):
    movie: UUID
    screen: UUID
    start_time: datetime
    price: float

@show_router.post("/admin/create")
async def create_show(show: CreateShowRequest, current_user: Users = Depends(require_roles(UserRole.admin))):
    try:
        existing_movie = await Movie.find_one(Movie.id == show.movie)
        if not existing_movie:
            raise HTTPException(status_code=404, detail="Movie not found")
        existing_screen = await Screen.find_one(Screen.id == show.screen)
        if not existing_screen:
            raise HTTPException(status_code=404, detail="Screen not found")
        new_show = Show(movie=show.movie, screen=show.screen, start_time=show.start_time, price=show.price)
        await new_show.save()
        return {"message": "Show created successfully", "show": new_show}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {e}")

@show_router.get("/get_all")
async def get_all_shows(current_user: Users = Depends(require_roles(UserRole.admin, UserRole.user))):
    try:
        shows = await Show.find_all().to_list()
        return {"message": "Shows fetched successfully", "shows": shows}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {e}")

@show_router.get("/get/{show_id}")
async def get_show(show_id: UUID, current_user: Users = Depends(require_roles(UserRole.admin, UserRole.user))):
    try:
        existing_show = await Show.find_one(Show.id == show_id, Show.active == True)
        if not existing_show:
            raise HTTPException(status_code=404, detail="Show not found")
        # screen = await Screen.find_one(Screen.id == existing_show.screen)
        seats = await Seat.find_all(Seat.screen == existing_show.screen).to_list()
        seat_layout = []
        for seat in seats:
            seat_layout.append({
                "row": seat.row,
                "column": seat.column,
                "is_booked": seat.is_booked
            })
        return {"message": "Show fetched successfully", "show": existing_show, "seat_layout": seat_layout}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {e}")

@show_router.get("/get/{show_id}/seats")
async def get_seats(show_id: UUID, current_user: Users = Depends(require_roles(UserRole.admin, UserRole.user))):
    try:
        existing_show = await Show.find_one(Show.id == show_id, Show.active == True)
        if not existing_show:
            raise HTTPException(status_code=404, detail="Show not found")
        seats = await Seat.find_all(Seat.screen == existing_show.screen).to_list()
        seat_layout = []
        for seat in seats:
            seat_layout.append({
                "row": seat.row,
                "column": seat.column,
                "is_booked": seat.is_booked
            })
        return {"message": "Seats fetched successfully", "seat_layout": seat_layout}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {e}")