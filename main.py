from fastapi import FastAPI, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import SessionLocal, engine
import models


models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Movie Ticket Booking API")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class MovieSchema(BaseModel):
    id: int
    name: str
    seats: int

class BookingSchema(BaseModel):
    movie_id: int
    customer_name: str



@app.post("/add-movie")
def add_movie(movie: MovieSchema, db: Session = Depends(get_db)):
    movie_obj = models.Movie(id=movie.id, name=movie.name, seats=movie.seats)
    db.add(movie_obj)
    db.commit()
    return {"message": f"Movie '{movie.name}' added!"}


@app.get("/movies")
def get_movies(db: Session = Depends(get_db)):
    return db.query(models.Movie).all()


@app.post("/book-ticket")
def book_ticket(data: BookingSchema, db: Session = Depends(get_db)):
    movie = db.query(models.Movie).filter(models.Movie.id == data.movie_id).first()

    if not movie:
        return {"message": "Movie not found"}

    if movie.seats <= 0:
        return {"message": "No seats available"}

    movie.seats -= 1

    booking = models.Booking(movie_id=data.movie_id, customer_name=data.customer_name)
    db.add(booking)
    db.commit()

    return {"message": "Ticket booked!", "movie": movie.name}


@app.get("/bookings")
def get_bookings(db: Session = Depends(get_db)):
    return db.query(models.Booking).all()
