import time

from app import db
from app.models import Alert
from app.storage import storage_service


class AlertService:

    def __init__(self):

        self.last_alert_time = 0
        self.alert_interval = 10

    # ========================================================
    # INITIALIZE
    # ========================================================

    def init_app(self, app):

        self.alert_interval = app.config.get(
            "ALERT_INTERVAL",
            10
        )

    # ========================================================
    # CREATE ALERT
    # ========================================================

    def create_alert(self, frame, confidence):

        current_time = time.time()

        # ----------------------------------------------------
        # Prevent duplicate alerts
        # ----------------------------------------------------

        if (
            current_time - self.last_alert_time
            < self.alert_interval
        ):

            return None

        try:

            # ------------------------------------------------
            # Save snapshot
            # ------------------------------------------------

            image_path = storage_service.save_snapshot(
                frame
            )

            if not image_path:

                print(
                    "ALERT ERROR: "
                    "Snapshot could not be saved."
                )

                return None

            # ------------------------------------------------
            # Create database record
            # ------------------------------------------------

            alert = Alert(
                image_path=image_path,
                confidence=float(confidence),
                status="New"
            )

            db.session.add(alert)

            db.session.commit()

            # ------------------------------------------------
            # Update alert timer
            # ------------------------------------------------

            self.last_alert_time = current_time

            # ------------------------------------------------
            # Terminal output
            # ------------------------------------------------

            print("=" * 60)
            print("SMARTGUARD ALERT")
            print("=" * 60)
            print("Person detected")
            print("Alert ID   :", alert.id)
            print("Image      :", image_path)
            print(
                "Confidence :",
                f"{float(confidence) * 100:.1f}%"
            )
            print("=" * 60)

            return alert

        except Exception as e:

            db.session.rollback()

            print("=" * 60)
            print("ALERT SERVICE ERROR")
            print(e)
            print("=" * 60)

            return None


alert_service = AlertService()