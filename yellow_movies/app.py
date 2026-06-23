from flask import Flask, render_template, request, g, redirect, url_for, jsonify, flash
import sqlite3
import random
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "movies.db")

app = Flask(__name__)
app.secret_key = "dev"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS movies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        year INTEGER,
        rating REAL DEFAULT 0,
        genres TEXT,
        description TEXT,
        poster_url TEXT,
        trailer_url TEXT,
        trending INTEGER DEFAULT 0,
        top_rated INTEGER DEFAULT 0
    )
    """)

    count = cursor.execute("SELECT COUNT(*) FROM movies").fetchone()[0]
    if count == 0:
        cursor.executemany("""
        INSERT INTO movies
        (title, year, rating, genres, description, poster_url, trailer_url, trending, top_rated)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            ("The Dark Knight", 2008, 9.0, "Action, Thriller", "Batman vs Joker", "", "", 1, 1),
            ("Toy Story", 1995, 8.3, "Family, Animation", "Toys come alive", "", "", 1, 1),
            ("Titanic", 1997, 7.9, "Romance, Drama", "Love story", "", "", 0, 1),
            ("Avengers: Endgame", 2019, 8.4, "Action, Sci-Fi", "Heroes save world", "", "", 1, 1)
        ])

    conn.commit()
    conn.close()


with app.app_context():
    init_db()


def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DB_PATH)
        db.row_factory = sqlite3.Row
    return db


@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()


def query_db(query, args=(), one=False):
    cur = get_db().execute(query, args)
    rv = cur.fetchall()
    cur.close()
    return (rv[0] if rv else None) if one else rv


def get_movie(movie_id):
    return query_db("SELECT * FROM movies WHERE id=?", (movie_id,), one=True)


def search_movies(term):
    like = f"%{term}%"
    return query_db(
        "SELECT * FROM movies WHERE title LIKE ? OR genres LIKE ? ORDER BY rating DESC",
        (like, like),
    )


MOOD_MAP = {
    "happy": ["Comedy", "Adventure", "Feel-Good"],
    "sad": ["Inspirational", "Drama", "Uplifting"],
    "romantic": ["Romance", "Romantic Comedy"],
    "bored": ["Popular", "Top Rated"],
    "family": ["Family", "Animation"],
    "scared": ["Horror", "Thriller"],
    "excited": ["Action", "Sci-Fi", "Superhero"],
}


def recommend_by_mood(mood, limit=12):
    genres = MOOD_MAP.get(mood.lower(), [])
    if not genres:
        return []
    placeholders = " OR ".join(["genres LIKE ?" for _ in genres])
    args = [f"%{genre}%" for genre in genres]
    q = f"SELECT * FROM movies WHERE ({placeholders}) ORDER BY rating DESC LIMIT ?"
    rows = query_db(q, args + [limit])
    return rows


def get_trending(limit=8):
    return query_db("SELECT * FROM movies WHERE trending=1 ORDER BY rating DESC LIMIT ?", (limit,))


def get_top_rated(limit=8):
    return query_db("SELECT * FROM movies WHERE top_rated=1 ORDER BY rating DESC LIMIT ?", (limit,))


def get_random_movie():
    rows = query_db("SELECT * FROM movies")
    return random.choice(rows) if rows else None


@app.route("/")
def index():
    trending = get_trending()
    top_rated = get_top_rated()
    return render_template("index.html", trending=trending, top_rated=top_rated)


@app.route("/search")
def search():
    q = request.args.get("q", "")
    results = []
    if q:
        results = search_movies(q)
    return render_template("search.html", results=results, query=q)


@app.route("/movie/<int:movie_id>")
def movie_detail(movie_id):
    movie = get_movie(movie_id)
    if not movie:
        flash("Movie not found")
        return redirect(url_for("index"))
    return render_template("movie_detail.html", movie=movie)


@app.route("/recommend/<mood>")
def recommend(mood):
    movies = recommend_by_mood(mood, limit=12)
    return render_template("recommend.html", movies=movies, mood=mood.title())


@app.route("/api/recommend/<mood>")
def api_recommend(mood):
    movies = recommend_by_mood(mood, limit=50)
    return jsonify([dict(m) for m in movies])


@app.route("/random")
def random_movie():
    m = get_random_movie()
    if not m:
        flash("No movies available")
        return redirect(url_for("index"))
    return redirect(url_for("movie_detail", movie_id=m["id"]))


@app.route("/what_should_i_watch")
def what_should_i_watch():
    # Pick a random mood then a top movie from that mood
    mood = random.choice(list(MOOD_MAP.keys()))
    movies = recommend_by_mood(mood, limit=10)
    if movies:
        movie = random.choice(movies)
        return redirect(url_for("movie_detail", movie_id=movie["id"]))
    return redirect(url_for("random_movie"))


@app.route("/admin")
def admin():
    movies = query_db("SELECT * FROM movies ORDER BY id DESC")
    return render_template("admin.html", movies=movies)


@app.route("/admin/add", methods=["GET", "POST"])
def admin_add():
    if request.method == "POST":
        title = request.form.get("title")
        year = request.form.get("year") or None
        rating = float(request.form.get("rating") or 0)
        genres = request.form.get("genres")
        description = request.form.get("description")
        poster = request.form.get("poster_url")
        trailer = request.form.get("trailer_url")
        trending = 1 if request.form.get("trending") else 0
        top_rated = 1 if request.form.get("top_rated") else 0
        db = get_db()
        db.execute(
            "INSERT INTO movies (title, year, rating, genres, description, poster_url, trailer_url, trending, top_rated) VALUES (?,?,?,?,?,?,?,?,?)",
            (title, year, rating, genres, description, poster, trailer, trending, top_rated),
        )
        db.commit()
        flash("Movie added")
        return redirect(url_for("admin"))
    return render_template("add_movie.html")


@app.route("/admin/edit/<int:movie_id>", methods=["GET", "POST"])
def admin_edit(movie_id):
    movie = get_movie(movie_id)
    if not movie:
        flash("Movie not found")
        return redirect(url_for("admin"))
    if request.method == "POST":
        db = get_db()
        db.execute(
            "UPDATE movies SET title=?, year=?, rating=?, genres=?, description=?, poster_url=?, trailer_url=?, trending=?, top_rated=? WHERE id=?",
            (
                request.form.get("title"),
                request.form.get("year"),
                float(request.form.get("rating") or 0),
                request.form.get("genres"),
                request.form.get("description"),
                request.form.get("poster_url"),
                request.form.get("trailer_url"),
                1 if request.form.get("trending") else 0,
                1 if request.form.get("top_rated") else 0,
                movie_id,
            ),
        )
        db.commit()
        flash("Movie updated")
        return redirect(url_for("admin"))
    return render_template("edit_movie.html", movie=movie)


@app.route("/admin/delete/<int:movie_id>", methods=["POST"])
def admin_delete(movie_id):
    db = get_db()
    db.execute("DELETE FROM movies WHERE id=?", (movie_id,))
    db.commit()
    flash("Movie deleted")
    return redirect(url_for("admin"))


if __name__ == "__main__":
    app.run(debug=True)
