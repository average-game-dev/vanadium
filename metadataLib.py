from platformdirs import user_data_dir
import os
import sqlite3
from metadataNormalizersLib import get_unified_metadata
import hashlib
from PIL import Image
import io
import ffmpeg

class SQL_Metadata_Provider:
    def __init__(self, databaseFile):

        db_dir = user_data_dir("Vanadium")
        os.makedirs(db_dir, exist_ok=True)

        self.coverCache = os.path.join(db_dir, "coverCache")
        os.makedirs(self.coverCache, exist_ok=True)

        db_path = os.path.join(db_dir, databaseFile)

        self.conn = sqlite3.connect(db_path)
        self.conn.execute("""
        CREATE TABLE IF NOT EXISTS tracks (
            id INTEGER PRIMARY KEY,
            path TEXT UNIQUE,

            title TEXT,
            artist TEXT,
            album TEXT,
            albumartist TEXT,

            duration REAL,

            cover_hash TEXT
        )
        """)

    def process_cover(self, raw_art):
        if not raw_art: return None
        
        # Hash the RAW bytes so we only store this image ONCE 
        # even if it's in 100 different MP3 files.
        img_hash = hashlib.md5(raw_art).hexdigest()
        target_path = os.path.join(self.covers_dir, f"{img_hash}.webp")
        
        if not os.path.exists(target_path):
            try:
                img = Image.open(io.BytesIO(raw_art))
                img.convert("RGB").thumbnail((256, 256))
                img.save(target_path, "WEBP", quality=80)
            except:
                return None
        return img_hash

    def get_metadata(self, track_path):
        # 1. Quick Path Lookup
        res = self.conn.execute("SELECT * FROM tracks WHERE path = ?", (track_path,)).fetchone()
        if res: return dict(res)

        # 2. Cache Miss - Process the file
        meta = get_unified_metadata(track_path)
        if not meta: return None

        # 3. Handle Duration & Cover
        duration = 0.0
        try:
            duration = float(ffmpeg.probe(track_path)['format']['duration'])
        except: pass

        c_hash = self.process_cover(meta["coverArt"])

        # 4. Save to SQL
        self.conn.execute("""
            INSERT INTO tracks (path, title, artist, album, duration, cover_hash)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (track_path, meta["trackTitle"], meta["leadArtist"], meta["albumTitle"], duration, c_hash))
        self.conn.commit()
        
        return self.get_metadata(track_path)
