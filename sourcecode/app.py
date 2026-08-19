from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3

app = FastAPI(title="Movie API")

DATABASE = "movies.db"


# -----------------------------
# Database connect
# -----------------------------
def get_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# -----------------------------
# Create Database table
# -----------------------------
def create_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS movies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        director TEXT NOT NULL,
        year INTEGER NOT NULL,
        genre TEXT NOT NULL
    )
    """)

    conn.commit()
    conn.close()


create_table()


# -----------------------------
# Database model
# -----------------------------
class Movie(BaseModel):
    title: str
    director: str
    year: int
    genre: str


# =====================================================
# Get all movies data
# =====================================================
@app.get("/movies")
def get_movies():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM movies")
    movies = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return movies


# =====================================================
# Get data by ID
# =====================================================
@app.get("/movies/{movie_id}")
def get_movie(movie_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM movies WHERE id=?", (movie_id,))
    movie = cursor.fetchone()

    conn.close()

    if movie is None:
        raise HTTPException(status_code=404, detail="Movie not found")

    return dict(movie)


# =====================================================
# Add Movie
# =====================================================
@app.post("/movies")
def add_movie(movie: Movie):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO movies(title,director,year,genre)
        VALUES(?,?,?,?)
    """, (movie.title, movie.director, movie.year, movie.genre))

    conn.commit()
    new_id = cursor.lastrowid
    conn.close()

    return {
        "message": "Movie added successfully",
        "id": new_id
    }


# =====================================================
# Update Movie
# =====================================================
@app.put("/movies/{movie_id}")
def update_movie(movie_id: int, movie: Movie):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM movies WHERE id=?", (movie_id,))
    if cursor.fetchone() is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Movie not found")

    cursor.execute("""
        UPDATE movies
        SET title=?, director=?, year=?, genre=?
        WHERE id=?
    """, (
        movie.title,
        movie.director,
        movie.year,
        movie.genre,
        movie_id
    ))

    conn.commit()
    conn.close()

    return {"message": "Movie updated successfully"}


# =====================================================
# Remove Movie
# =====================================================
@app.delete("/movies/{movie_id}")
def delete_movie(movie_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM movies WHERE id=?", (movie_id,))
    if cursor.fetchone() is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Movie not found")

    cursor.execute("DELETE FROM movies WHERE id=?", (movie_id,))
    conn.commit()
    conn.close()

    return {"message": "Movie deleted successfully"}
