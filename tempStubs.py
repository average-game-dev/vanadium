import os
import io
from platformdirs import user_data_dir
from PIL import Image
import ffmpeg
from metadataNormalizersLib import get_unified_metadata
from pathlib import Path

APP_NAME = "Vanadium"


def _process_cover(raw_art, cover_dir):
    print("\n=========================")
    print("PROCESS COVER START")
    print("=========================")

    print("raw_art exists:", raw_art is not None)

    if not raw_art:
        print("No raw_art provided, returning None")
        return None

    try:
        print("raw_art type:", type(raw_art))
        print("raw_art byte length:", len(raw_art))
    except Exception as e:
        print("Could not inspect raw_art:", e)

    try:
        print("Opening image from raw bytes...")
        img = Image.open(io.BytesIO(raw_art)).convert("RGB")
        print("Image successfully opened")
    except Exception as e:
        print("FAILED TO OPEN IMAGE:", e)
        return None

    try:
        w, h = img.size
        print("Original image size:", w, "x", h)

        # center crop square from middle
        side = min(w, h)
        left = (w - side) // 2
        top = (h - side) // 2

        print("Crop calculations:")
        print("side =", side)
        print("left =", left)
        print("top =", top)

        img = img.crop((left, top, left + side, top + side))

        print("Crop complete")
        print("New size after crop:", img.size)
    except Exception as e:
        print("FAILED DURING CROPPING:", e)
        return None

    try:
        print("Resizing to 256x256...")
        img = img.resize((256, 256), Image.Resampling.LANCZOS)
        print("Resize complete")
    except Exception as e:
        print("FAILED DURING RESIZE:", e)
        return None

    try:
        print("Ensuring cover directory exists...")
        print("cover_dir =", cover_dir)

        os.makedirs(cover_dir, exist_ok=True)

        print("Directory ready")
    except Exception as e:
        print("FAILED TO CREATE DIRECTORY:", e)
        return None

    try:
        print("Generating filename...")

        filename = f"cover_{abs(hash(raw_art))}.webp"

        print("filename =", filename)

        path = os.path.join(cover_dir, filename)

        print("full output path =", path)
    except Exception as e:
        print("FAILED DURING PATH GENERATION:", e)
        return None

    try:
        print("Saving WEBP...")
        img.save(path, "WEBP", quality=85, method=6)
        print("WEBP SAVE COMPLETE")
    except Exception as e:
        print("FAILED TO SAVE WEBP:", e)
        return None

    print("Returning cover path:", path)

    print("=========================")
    print("PROCESS COVER END")
    print("=========================\n")

    return Path(path).as_uri()


def get_metadata(track_path):
    """
    Returns a metadata dictionary:
    {
        title,
        artist,
        album,
        albumartist,
        duration,
        cover_path
    }
    """

    print("\n========================================")
    print("GET METADATA START")
    print("========================================")

    print("track_path =", track_path)

    try:
        print("Checking if track exists:", os.path.exists(track_path))
    except Exception as e:
        print("Failed existence check:", e)

    try:
        data_dir = user_data_dir(APP_NAME)
        cover_dir = os.path.join(data_dir, "coverCache")

        print("data_dir =", data_dir)
        print("cover_dir =", cover_dir)
    except Exception as e:
        print("FAILED TO SETUP DIRECTORIES:", e)
        return None

    try:
        print("Calling get_unified_metadata...")
        meta = get_unified_metadata(track_path)

        print("Metadata returned:", meta is not None)

        if meta:
            print("Metadata keys:", list(meta.keys()))
        else:
            print("Metadata object is None")
    except Exception as e:
        print("FAILED TO GET UNIFIED METADATA:", e)
        return None

    if not meta:
        print("No metadata found, returning None")
        return None

    # duration
    duration = 0.0

    try:
        print("Probing duration with ffmpeg...")

        probe = ffmpeg.probe(track_path)

        print("ffmpeg probe successful")

        duration = float(probe['format']['duration'])

        print("duration =", duration)
    except Exception as e:
        print("FAILED TO GET DURATION:", e)

    try:
        print("Extracting coverArt from metadata...")

        cover_art = meta.get("coverArt")

        print("coverArt exists:", cover_art is not None)

        if cover_art:
            try:
                print("coverArt byte length:", len(cover_art))
            except Exception as e:
                print("Could not get coverArt length:", e)

        print("Processing cover...")
        cover_path = _process_cover(cover_art, cover_dir)

        print("cover_path =", cover_path)
    except Exception as e:
        print("FAILED TO PROCESS COVER:", e)
        cover_path = None

    result = {
        "path": track_path,
        "title": meta.get("trackTitle"),
        "artist": meta.get("leadArtist"),
        "album": meta.get("albumTitle"),
        "albumartist": meta.get("albumArtist"),
        "duration": duration,
        "cover_path": cover_path
    }

    print("\nFINAL METADATA RESULT:")
    for k, v in result.items():
        print(f"{k}: {v}")

    print("========================================")
    print("GET METADATA END")
    print("========================================\n")

    return result