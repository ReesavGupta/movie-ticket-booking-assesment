from datetime import datetime
from pydantic import BaseModel
from typing import List, Optional   
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from models.models import Screen, Seat, Users, UserRole
from auth.dependencies import require_roles

screen_router = APIRouter(prefix="/screen", tags=["Screen"])

class UpdateScreenRequest(BaseModel):
    name: Optional[str] = None
    seats: Optional[List[UUID]] = None

class SeatData(BaseModel):
    row: str
    column: int
    is_booked: bool
    price: float

class DefineSeatsRequest(BaseModel):
    seats: Optional[List[UUID]] = None
    seats_data_list: Optional[List[SeatData]] = None

@screen_router.put("/screens/{screen_id}")
async def update_screen(screen_id: UUID, screen: UpdateScreenRequest, current_user: Users = Depends(require_roles(UserRole.admin))):
    try:
        existing_screen = await Screen.find_one(Screen.id == screen_id)
        if not existing_screen:
            raise HTTPException(status_code=404, detail="Screen not found")
        screen_body = screen.model_dump(exclude_unset=True)
        for key, value in screen_body.items():
            setattr(existing_screen, key, value)
        existing_screen.updated_at = datetime.now()
        await existing_screen.save()
        return {"message": "Screen updated successfully", "screen": existing_screen}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {e}")

@screen_router.delete("/screens/{screen_id}")
async def delete_screen(screen_id: UUID, current_user: Users = Depends(require_roles(UserRole.admin))):
    try:
        existing_screen = await Screen.find_one(Screen.id == screen_id)
        if not existing_screen:
            raise HTTPException(status_code=404, detail="Screen not found")
        existing_screen.deleted_at = datetime.now()
        await existing_screen.save()
        return {"message": "Screen deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {e}")

@screen_router.post("/screens/{screen_id}/seats")
async def define_seats_for_screen(seat_details: DefineSeatsRequest, current_user: Users = Depends(require_roles(UserRole.admin))):
    try:
        existing_screen = await Screen.find_one(Screen.id == seat_details.screen_id)
        if not existing_screen:
            raise HTTPException(status_code=404, detail="Screen not found")
        
        if seat_details.seats:
            existing_seats = []
            for seat_id in seat_details.seats:
                existing_seat = await Seat.find_one(Seat.id == seat_id)
                if not existing_seat:
                    raise HTTPException(status_code=404, detail="Seat not found")
                existing_seats.append(existing_seat)
            existing_screen.seats.extend(existing_seats)
            await existing_screen.save()
            return {"message": "Seats added to screen successfully", "screen": existing_screen}
        elif seat_details.seats_data_list:
            new_seats = []
            for seat_data in seat_details.seats_data_list:
                new_seat = Seat(row=seat_data.row, column=seat_data.column, is_booked=seat_data.is_booked, price=seat_data.price, screen=existing_screen.id)
                await new_seat.save()
                new_seats.append(new_seat.id)
            existing_screen.seats.extend(new_seats)
            await existing_screen.save()
            return {"message": "Seats added to screen successfully", "screen": existing_screen}
        else:
            raise HTTPException(status_code=400, detail="No seats provided")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {e}")