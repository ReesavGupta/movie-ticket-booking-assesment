import datetime
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from models.models import Users, UserRole, Movie
from auth.dependencies import require_roles
from typing import Optional
from uuid import UUID

movie_router = APIRouter(prefix="/movie", tags=["Movie"])

class AddMovieRequest(BaseModel):
    title: str
    description: str
    genre: str
    rating: float
    duration: int
    release_date: datetime

class UpdateMovieRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    genre: Optional[str] = None
    rating: Optional[float] = None
    duration: Optional[int] = None
    release_date: Optional[datetime] = None

@movie_router.get("/get_all")
async def get_all_movies(current_user: Users = Depends(require_roles(UserRole.admin, UserRole.user))):
    if current_user.role == UserRole.admin:
        movies = await Movie.find_all().to_list()
        return {"message": "Movies fetched successfully", "movies": movies}
    elif current_user.role == UserRole.user:
        movies = await Movie.find_all(Movie.active == True).to_list()
        return {"message": "Movies fetched successfully", "movies": movies}
    else:
        raise HTTPException(status_code=403, detail="Unauthorized")

@movie_router.post("/create")
async def add_movie(movie: AddMovieRequest, current_user: Users = Depends(require_roles(UserRole.admin))):
    try:
        existing_movie = await Movie.find_one(Movie.title == movie.title)
        if existing_movie:
            raise HTTPException(status_code=400, detail="Movie already exists")
        new_movie = Movie(title=movie.title, description=movie.description, genre=movie.genre, rating=movie.rating, duration=movie.duration, release_date=movie.release_date)
        await new_movie.save()
        return {"message": "Movie added successfully", "movie": new_movie}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {e}")

@movie_router.put("/update/{movie_id}")
async def update_movie(movie_id: UUID, movie: UpdateMovieRequest, current_user: Users = Depends(require_roles(UserRole.admin))):
    try:
        existing_movie = await Movie.find_one(Movie.id == movie_id)
        if not existing_movie:
            raise HTTPException(status_code=404, detail="Movie not found")
        movie_body = movie.model_dump(exclude_unset=True)
        for key, value in movie_body.items():
            setattr(existing_movie, key, value)
        existing_movie.updated_at = datetime.now()
        await existing_movie.save()
        return {"message": "Movie updated successfully", "movie": existing_movie}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {e}")

@movie_router.delete("/delete/{movie_id}")
async def delete_movie(movie_id: UUID, current_user: Users = Depends(require_roles(UserRole.admin))):
    try:
        existing_movie = await Movie.find_one(Movie.id == movie_id)
        if not existing_movie:
            raise HTTPException(status_code=404, detail="Movie not found")
        existing_movie.deleted_at = datetime.now()
        await existing_movie.save()
        return {"message": "Movie deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {e}")
