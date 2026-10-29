import threading


class SecurityState:

    def __init__(self):
        self._lock = threading.Lock()

        # Default security state
        self.mode = "home"

        self.camera_enabled = True
        self.recording_enabled = True
        self.alerts_enabled = True

    def get_state(self):
        with self._lock:
            return {
                "mode": self.mode,
                "camera_enabled": self.camera_enabled,
                "recording_enabled": self.recording_enabled,
                "alerts_enabled": self.alerts_enabled,
            }

    def set_mode(self, mode):

        mode = mode.lower().strip()

        if mode not in {"home", "away", "sleep"}:
            return False

        with self._lock:

            self.mode = mode

            if mode == "home":
                self.camera_enabled = True
                self.recording_enabled = False
                self.alerts_enabled = False

            elif mode == "away":
                self.camera_enabled = True
                self.recording_enabled = True
                self.alerts_enabled = True

            elif mode == "sleep":
                self.camera_enabled = True
                self.recording_enabled = False
                self.alerts_enabled = True

        return True

    def set_camera(self, enabled):

        with self._lock:
            self.camera_enabled = bool(enabled)

    def set_recording(self, enabled):

        with self._lock:
            self.recording_enabled = bool(enabled)

    def set_alerts(self, enabled):

        with self._lock:
            self.alerts_enabled = bool(enabled)


security_state = SecurityState()