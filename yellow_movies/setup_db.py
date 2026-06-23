import sqlite3
import os

DB = os.path.join(os.path.dirname(__file__), 'movies.db')

schema = '''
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
);
'''

sample = [
    ("The Grand Adventure", 2020, 8.1, "Adventure, Comedy, Feel-Good", "A feel-good adventure.", "https://via.placeholder.com/300x450?text=Grand+Adventure", "", 1,1),
    ("Love in Spring", 2019, 7.2, "Romance, Romantic Comedy", "A sweet romantic story.", "https://via.placeholder.com/300x450?text=Love+in+Spring", "", 0,0),
    ("Night Fright", 2021, 6.8, "Horror, Thriller", "Scary thriller to keep you up.", "https://via.placeholder.com/300x450?text=Night+Fright", "", 1,0),
    ("Family Time", 2018, 7.9, "Family, Animation", "Fun for all ages.", "https://via.placeholder.com/300x450?text=Family+Time", "", 0,1),
    ("Space Battle", 2022, 8.5, "Action, Sci-Fi, Superhero", "A high-octane space adventure.", "https://via.placeholder.com/300x450?text=Space+Battle", "", 1,1),
    ("Rise Again", 2017, 8.0, "Inspirational, Drama", "An uplifting true story.", "https://via.placeholder.com/300x450?text=Rise+Again", "", 0,1),
    ("Laugh Out", 2016, 7.5, "Comedy, Feel-Good", "A joyful comedy.", "https://via.placeholder.com/300x450?text=Laugh+Out", "", 0,0),
    ("Popular Hit", 2023, 8.7, "Popular, Top Rated, Action", "Currently trending.", "https://via.placeholder.com/300x450?text=Popular+Hit", "", 1,1),
]

if __name__ == '__main__':
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.executescript(schema)
    # Only insert sample data if table is empty
    c.execute('SELECT COUNT(1) FROM movies')
    count = c.fetchone()[0]
    if count == 0:
        c.executemany('INSERT INTO movies (title,year,rating,genres,description,poster_url,trailer_url,trending,top_rated) VALUES (?,?,?,?,?,?,?,?,?)', sample)
        conn.commit()
        print('Sample data inserted')
    else:
        print('Database already initialized, skipping sample data insertion')
    conn.close()
    print('Database ready at', DB)
