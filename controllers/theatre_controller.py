import datetime
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from auth.dependencies import require_roles
from models.models import Screen, Theatre, Users, UserRole
from typing import List, Optional
from uuid import UUID

theatre_router = APIRouter(prefix="/theatre", tags=["Theatre"])

class CreateTheatreRequest(BaseModel):
    name: str
    location: str

class UpdateTheatreRequest(BaseModel):
    name: Optional[str] = None
    location: Optional[str] = None
    screens: Optional[List[UUID]] = None

class CreateScreenRequest(BaseModel):
    name: str
    seats: Optional[List[UUID]] = None

@theatre_router.post("/create")
async def create_theatre(theatre: CreateTheatreRequest, current_user: Users = Depends(require_roles(UserRole.admin))):
    try: 
        existing_theatre = await Theatre.find_one(Theatre.name == theatre.name)
        if existing_theatre:
            raise HTTPException(status_code=400, detail="Theatre already exists")
        new_theatre = Theatre(name=theatre.name, location=theatre.location)
        await new_theatre.save()
        return {"message": "Theatre created successfully", "theatre": new_theatre}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {e}")

@theatre_router.put("/update/{theatre_id}")
async def update_theatre(theatre_id: UUID, theatre: UpdateTheatreRequest, current_user: Users = Depends(require_roles(UserRole.admin))):
    try:
        existing_theatre = await Theatre.find_one(Theatre.id == theatre_id)
        if not existing_theatre:
            raise HTTPException(status_code=404, detail="Theatre not found")
        
        theatre_body = theatre.model_dump(exclude_unset=True)
        for key, value in theatre_body.items():
            setattr(existing_theatre, key, value)
        existing_theatre.updated_at = datetime.now()
        await existing_theatre.save()
        return {"message": "Theatre updated successfully", "theatre": existing_theatre}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {e}")

@theatre_router.delete("/delete/{theatre_id}")
async def delete_theatre(theatre_id: UUID, current_user: Users = Depends(require_roles(UserRole.admin))):
    try:
        existing_theatre = await Theatre.find_one(Theatre.id == theatre_id)
        if not existing_theatre:
            raise HTTPException(status_code=404, detail="Theatre not found")
        existing_theatre.deleted_at = datetime.now()
        await existing_theatre.save()
        return {"message": "Theatre deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {e}")

@theatre_router.post("/{theatre_id}/screens")
async def add_screen_to_theatre(theatre_id: UUID, screen: CreateScreenRequest, current_user: Users = Depends(require_roles(UserRole.admin))):
    try:
        existing_theatre = await Theatre.find_one(Theatre.id == theatre_id)
        if not existing_theatre:
            raise HTTPException(status_code=404, detail="Theatre not found")
        if screen.seats:
            new_screen = Screen(name=screen.name, seats=screen.seats, theatre=theatre_id)
            await new_screen.save()
            existing_theatre.screens.append(new_screen.id)
            await existing_theatre.save()
            return {"message": "Screen added to theatre successfully", "screen": new_screen}
        else:
            raise HTTPException(status_code=400, detail="Seats are required")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {e}")
