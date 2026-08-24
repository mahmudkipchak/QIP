from pathlib import Path
from datetime import datetime


class MetadataExtractor:
    """
    Extracts metadata from documents.
    """

    def extract(self, file_path: str, content):
        path = Path(file_path)

        return {
            "filename": path.name,
            "extension": path.suffix.lower(),
            "size": path.stat().st_size,
            "created": datetime.fromtimestamp(
                path.stat().st_ctime
            ).isoformat(),
            "modified": datetime.fromtimestamp(
                path.stat().st_mtime
            ).isoformat(),
            "content_type": type(content).__name__,
        }


metadata_extractor = MetadataExtractor()