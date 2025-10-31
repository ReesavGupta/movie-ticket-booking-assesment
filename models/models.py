from typing import List
from pydantic import BaseModel, Field
from enum import Enum
from uuid import UUID, uuid4
from datetime import datetime
from beanie import Document

class UserRole(Enum):
    admin = "1"
    user = "0"
class BookingStatus(Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"

class Users(Document):
    id: UUID = Field(default_factory=uuid4)
    name: str
    email: str
    password: str
    role: UserRole
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

class Seat(Document):
    id: UUID = Field(default_factory=uuid4)
    row: str
    column: int
    is_booked: bool
    price: float
    screen: UUID

class Movie(Document):
    id: UUID = Field(default_factory=uuid4)
    title: str
    description: str
    genre: str
    rating: float
    duration: int
    release_date: datetime
    
class Show(Document):
    id: UUID = Field(default_factory=uuid4)
    movie: UUID
    screen: UUID
    start_time: datetime
    active: bool
    price: float

class Booking(Document):
    id: UUID = Field(default_factory=uuid4)
    user: UUID
    show: UUID
    seats: List[UUID]
    status: BookingStatus
    total_price: float

class Screen(Document):
    id: UUID = Field(default_factory=uuid4)
    name: str
    seats: List[UUID] = Field(default_factory=list)
    theatre: UUID
    
class Theatre(Document):
    id: UUID = Field(default_factory=uuid4)
    name: str
    location: str
    screens: List[UUID] = Field(default_factory=list)
