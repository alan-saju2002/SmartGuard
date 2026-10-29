import cv2
import os
from datetime import datetime


class StorageService:

    def __init__(self):

        self.folder = "captured_images"

        if not os.path.exists(self.folder):
            os.makedirs(self.folder)

    def save_snapshot(self, frame):

        filename = datetime.now().strftime("%Y%m%d_%H%M%S") + ".jpg"

        filepath = os.path.join(
            self.folder,
            filename
        )

        cv2.imwrite(filepath, frame)

        return filepath


storage_service = StorageService()