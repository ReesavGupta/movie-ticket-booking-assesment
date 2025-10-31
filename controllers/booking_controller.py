from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from auth.dependencies import require_roles
from models.models import Booking, BookingStatus, Seat, Show, UserRole, Users

booking_router = APIRouter(prefix="/booking", tags=["Booking"])

class CreateBookingRequest(BaseModel):
    show: UUID
    seats: List[UUID]

@booking_router.post("/book")
async def create_booking(booking: CreateBookingRequest, current_user: Users = Depends(require_roles(UserRole.user))):
    try:
        existing_show = await Show.find_one(Show.id == booking.show, Show.active == True)
        if not existing_show:
            raise HTTPException(status_code=404, detail="Show not found")
        existing_seats = await Seat.find_all(Seat.id.in_(booking.seats)).to_list()
        if len(existing_seats) != len(booking.seats):
            raise HTTPException(status_code=404, detail="Some seats are not available")
        for seat in existing_seats:
            if seat.is_booked:
                raise HTTPException(status_code=400, detail="Some seats are already booked")
        new_booking = Booking(user=current_user.id, show=booking.show, seats=booking.seats, status=BookingStatus.CONFIRMED, total_price=existing_show.price * len(booking.seats))
        await new_booking.save()
        for seat in existing_seats:
            seat.is_booked = True
            await seat.save()
        return {"message": "Booking confirmed successfully", "booking": new_booking}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {e}")

@booking_router.get("/user/get_all")
async def get_all_bookings(current_user: Users = Depends(require_roles(UserRole.user))):
    try:
        bookings = await Booking.find_all(Booking.user == current_user.id).to_list()
        return {"message": "Bookings fetched successfully", "bookings": bookings}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {e}")

@booking_router.delete("/user/delete/{booking_id}")
async def delete_booking(booking_id: UUID, current_user: Users = Depends(require_roles(UserRole.user))):
    try:
        existing_booking = await Booking.find_one(Booking.id == booking_id, Booking.user == current_user.id)
        if not existing_booking:
            raise HTTPException(status_code=404, detail="Booking not found")
        existing_booking.status = BookingStatus.CANCELLED
        await existing_booking.save()
        for seat in existing_booking.seats:
            existing_seat = await Seat.find_one(Seat.id == seat, Seat.is_booked == True)
            if existing_seat:
                existing_seat.is_booked = False
                await existing_seat.save()
            else:
                raise HTTPException(status_code=400, detail="Seat is not booked")
        return {"message": "Booking cancelled successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {e}")