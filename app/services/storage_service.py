import os
import cv2
from datetime import datetime


class StorageService:

    def __init__(self):

        # ----------------------------------------------------
        # Project root
        # ----------------------------------------------------

        self.project_root = os.path.abspath(
            os.path.join(
                os.path.dirname(__file__),
                "..",
                ".."
            )
        )

        # ----------------------------------------------------
        # Image storage folder
        # ----------------------------------------------------

        self.upload_folder = os.path.join(
            self.project_root,
            "captured_images"
        )

        # Create folder automatically

        os.makedirs(
            self.upload_folder,
            exist_ok=True
        )

    # ========================================================
    # SAVE SNAPSHOT
    # ========================================================

    def save_snapshot(self, frame):

        if frame is None:

            print(
                "STORAGE ERROR: Frame is None"
            )

            return None

        try:

            # ------------------------------------------------
            # Generate filename
            # ------------------------------------------------

            timestamp = datetime.now().strftime(
                "%Y%m%d_%H%M%S_%f"
            )

            filename = (
                f"alert_{timestamp}.jpg"
            )

            # ------------------------------------------------
            # Full path
            # ------------------------------------------------

            full_path = os.path.join(
                self.upload_folder,
                filename
            )

            # ------------------------------------------------
            # Save image
            # ------------------------------------------------

            success = cv2.imwrite(
                full_path,
                frame
            )

            if not success:

                print(
                    "STORAGE ERROR: "
                    "Could not save image"
                )

                return None

            # ------------------------------------------------
            # Database path
            # ------------------------------------------------

            relative_path = os.path.join(
                "captured_images",
                filename
            ).replace("\\", "/")

            print(
                "Snapshot saved:",
                relative_path
            )

            return relative_path

        except Exception as e:

            print("=" * 60)
            print("STORAGE ERROR")
            print(e)
            print("=" * 60)

            return None

    # ========================================================
    # DELETE SNAPSHOT
    # ========================================================

    def delete_snapshot(self, image_path):

        try:

            if not image_path:
                return False

            # Convert database path into actual path

            filename = os.path.basename(
                image_path
            )

            full_path = os.path.join(
                self.upload_folder,
                filename
            )

            if os.path.exists(full_path):

                os.remove(full_path)

                return True

        except Exception as e:

            print(
                "DELETE SNAPSHOT ERROR:",
                e
            )

        return False


storage_service = StorageService()