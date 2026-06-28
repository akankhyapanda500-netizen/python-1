import os
import shutil
from datetime import datetime
from .config import ARCHIVE_DIR, ERROR_DIR
from .utils import logger

def archive_file(filepath, success=True):
    """
    Moves a processed file to the archive or error directory.
    Adds a timestamp prefix to avoid name collisions.
    """
    if not os.path.exists(filepath):
        logger.error(f"Cannot archive file, path does not exist: {filepath}")
        return

    filename = os.path.basename(filepath)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    new_filename = f"{timestamp}_{filename}"
    
    target_dir = ARCHIVE_DIR if success else ERROR_DIR
    target_path = os.path.join(target_dir, new_filename)

    try:
        shutil.move(filepath, target_path)
        status = "archived" if success else "sent to error folder"
        logger.info(f"File '{filename}' successfully {status} as '{new_filename}'")
        return target_path
    except Exception as e:
        logger.error(f"Failed to move file {filepath} to {target_path}: {e}")
        raise
