import threading
import time
from datetime import datetime


# ============================================================
# DEMO CALL SERVICE
# ============================================================

class CallService:

    def __init__(self):

        self.demo_mode = True

        print("=" * 60)
        print("SMARTGUARD CALL SERVICE")
        print("=" * 60)
        print("MODE: DEMO CALL MODE")
        print("Twilio: Not configured")
        print("Real phone calls are disabled.")
        print("=" * 60)


    # ========================================================
    # CHECK CONFIGURATION
    # ========================================================

    def is_configured(self):

        # Demo mode is always available.
        return True


    # ========================================================
    # MAKE DEMO CALL
    # ========================================================

    def make_call(
        self,
        phone_number,
        contact_name="Emergency Contact"
    ):

        if not phone_number:

            print("=" * 60)
            print("DEMO CALL ERROR")
            print("Phone number is empty.")
            print("=" * 60)

            return False


        print("=" * 60)
        print("SMARTGUARD DEMO CALL")
        print("=" * 60)

        print(
            "Time:",
            datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )
        )

        print(
            "Contact:",
            contact_name
        )

        print(
            "Phone:",
            phone_number
        )

        print(
            "Status: CALL INITIATED"
        )

        print(
            "Mode: DEMO"
        )

        print(
            "Message:"
        )

        print(
            "SmartGuard security alert."
        )

        print(
            "This is a demo emergency call."
        )

        print(
            "Please check your system."
        )

        print("=" * 60)


        # ----------------------------------------------------
        # SIMULATE CALL PROCESSING
        # ----------------------------------------------------

        time.sleep(2)


        print("=" * 60)
        print("DEMO CALL COMPLETED")
        print(
            "Contact:",
            contact_name
        )

        print(
            "Phone:",
            phone_number
        )

        print(
            "Result: SUCCESS"
        )

        print("=" * 60)


        return True


    # ========================================================
    # ASYNCHRONOUS DEMO CALL
    # ========================================================

    def make_call_async(
        self,
        phone_number,
        contact_name="Emergency Contact"
    ):

        if not phone_number:

            print(
                "DEMO CALL ERROR: "
                "Phone number is empty."
            )

            return False


        thread = threading.Thread(
            target=self.make_call,
            args=(
                phone_number,
                contact_name
            ),
            daemon=True
        )

        thread.start()


        print(
            "Demo call thread started."
        )


        return True


# ============================================================
# GLOBAL CALL SERVICE
# ============================================================

call_service = CallService()