from mutagen import File
import ffmpeg


class MissingTag:
    def __init__(self, default="Unknown"):
        self.text = [default]


class MissingAPIC:
    def __init__(self):
        self.data = None


def get_duration(filepath):
    try:
        probe = ffmpeg.probe(filepath)
        return float(probe["format"]["duration"])
    except Exception:
        return 0.0


def _normalize_value(val):
    """
    Normalize mutagen values into clean Python strings.
    """

    if val is None:
        return "Unknown"

    # ID3 text frames
    if hasattr(val, "text"):
        try:
            if not val.text:
                return "Unknown"

            return str(val.text[0]).strip()
        except Exception:
            return "Unknown"

    # lists (Vorbis / MP4 / etc.)
    if isinstance(val, list):
        if not val:
            return "Unknown"

        item = val[0]

        # nested text frame
        if hasattr(item, "text"):
            try:
                return str(item.text[0]).strip()
            except Exception:
                return "Unknown"

        # MP4 tuples like [(1, 12)]
        if isinstance(item, tuple):
            try:
                return str(item[0]).strip()
            except Exception:
                return str(item).strip()

        return str(item).strip()

    # tuples
    if isinstance(val, tuple):
        try:
            return str(val[0]).strip()
        except Exception:
            return str(val).strip()

    # fallback
    return str(val).strip()


def _extract_cover_art(audio):
    """
    Extract embedded artwork from:
    - ID3 (MP3)
    - FLAC
    - MP4/M4A
    """

    # =========================
    # ID3 / MP3
    # =========================
    try:
        for tag in audio.values():
            if hasattr(tag, "FrameID") and tag.FrameID == "APIC":
                return tag.data
    except Exception:
        pass

    # =========================
    # FLAC
    # =========================
    try:
        if hasattr(audio, "pictures") and audio.pictures:
            return audio.pictures[0].data
    except Exception:
        pass

    # =========================
    # MP4 / M4A
    # =========================
    try:
        if "covr" in audio:
            return bytes(audio["covr"][0])
    except Exception:
        pass

    return None


def get_unified_metadata(filepath):
    """
    Returns normalized metadata dictionary.

    Always give this an absolute path.
    """

    audio = File(filepath)

    if audio is None:
        return None

    mapping = {
        "trackTitle":  ["TIT2", "title", "\xa9nam"],
        "leadArtist":  ["TPE1", "artist", "\xa9ART"],
        "albumTitle":  ["TALB", "album", "\xa9alb"],
        "yearMade":    ["TDRC", "date", "\xa9day"],
        "titleGenre":  ["TCON", "genre", "\xa9gen"],
        "trackNumber": ["TRCK", "tracknumber", "trkn"],
        "comments":    ["COMM", "description", "\xa9cmt"]
    }

    metadata = {}

    def fetch(keys):
        for k in keys:
            try:
                if k in audio:
                    return _normalize_value(audio[k])
            except Exception:
                continue

        return "Unknown"

    # =========================
    # Text metadata
    # =========================
    for field, keys in mapping.items():
        metadata[field] = fetch(keys)

    # =========================
    # Cover art
    # =========================
    metadata["coverArt"] = _extract_cover_art(audio)

    # =========================
    # File info
    # =========================
    metadata["filepath"] = filepath
    metadata["trackDuration"] = float(get_duration(filepath))

    return metadata