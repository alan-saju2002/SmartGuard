import os
os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = "threads;1"
os.environ["OPENCV_VIDEOIO_PRIORITY_MSMF"] = "0"

import cv2
import threading
import time
import numpy as np
from datetime import datetime


def create_placeholder_frame(title="FEED UNAVAILABLE", subtitle="Connecting...", width=640, height=360):
    """Generate a clean dark security camera placeholder frame with live clock."""
    frame = np.zeros((height, width, 3), dtype=np.uint8)
    frame[:] = (15, 23, 42)  # Dark slate background #0f172a

    # Grid lines
    for x in range(0, width, 40):
        cv2.line(frame, (x, 0), (x, height), (22, 33, 58), 1)
    for y in range(0, height, 40):
        cv2.line(frame, (0, y), (width, y), (22, 33, 58), 1)

    # Frame border
    cv2.rectangle(frame, (10, 10), (width - 10, height - 10), (59, 130, 246), 1)

    # Header title
    cv2.putText(frame, "SMARTGUARD AI SURVEILLANCE", (25, 45),
                cv2.FONT_HERSHEY_SIMPLEX, 0.65, (56, 189, 248), 2)

    # Status badge
    timestamp_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cv2.putText(frame, timestamp_str, (width - 230, 45),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (148, 163, 184), 1)

    # Main message
    cv2.putText(frame, str(title).upper(), (width // 2 - 180, height // 2 - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.75, (239, 68, 68), 2)

    # Subtitle
    cv2.putText(frame, str(subtitle), (width // 2 - 190, height // 2 + 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (203, 213, 225), 1)

    # Bottom status
    cv2.putText(frame, "STATUS: STANDBY / CHECKING SIGNAL", (25, height - 25),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, (100, 116, 139), 1)

    return frame


class SingleCameraStream:
    """Manages an isolated camera feed or video file capture loop safely."""

    def __init__(self, source=0):
        self.source = source
        self.parsed_source = self._parse_source(source)
        self.cap = None
        self.frame = None
        self.lock = threading.Lock()
        self.running = False
        self.thread = None
        self.is_file_source = False
        self.fps = 30.0

    def _parse_source(self, src):
        if isinstance(src, str) and src.isdigit():
            return int(src)
        return src

    def start(self):
        with self.lock:
            if self.running:
                return True

            print("=" * 60)
            print(f"STARTING STREAM FOR SOURCE: {self.source}")
            print("=" * 60)

            self.is_file_source = False
            self.cap = None

            try:
                if isinstance(self.parsed_source, int):
                    print(f"Attempting camera index {self.parsed_source} via DirectShow...")
                    cap = cv2.VideoCapture(self.parsed_source, cv2.CAP_DSHOW)
                    if not cap.isOpened():
                        print("DirectShow failed. Trying default backend...")
                        cap.release()
                        cap = cv2.VideoCapture(self.parsed_source)
                    self.cap = cap
                else:
                    source_str = str(self.parsed_source)
                    if os.path.exists(source_str) or any(source_str.lower().endswith(ext) for ext in [".mp4", ".avi", ".mov", ".mkv", ".webm"]):
                        self.is_file_source = True
                        print(f"Opening recorded video file: {source_str}")
                    else:
                        print(f"Opening camera stream URL: {source_str}")
                    self.cap = cv2.VideoCapture(source_str)

                if self.cap and self.cap.isOpened():
                    fps_val = self.cap.get(cv2.CAP_PROP_FPS)
                    if fps_val and 0 < fps_val < 120:
                        self.fps = fps_val
                    else:
                        self.fps = 30.0

                    if not self.is_file_source:
                        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

                    success, first_frame = self.cap.read()
                    if success and first_frame is not None:
                        self.frame = first_frame.copy()
                    else:
                        self.frame = create_placeholder_frame(
                            f"CAMERA {self.source}",
                            "Connected, awaiting frames..."
                        )
                else:
                    print(f"Camera source {self.source} cannot be opened directly. Using fallback frame.")
                    if self.cap:
                        self.cap.release()
                        self.cap = None
                    self.frame = create_placeholder_frame(
                        f"CAMERA {self.source} OFFLINE",
                        "Device not found or video unavailable"
                    )

            except Exception as e:
                print(f"Error opening camera source {self.source}: {e}")
                self.cap = None
                self.frame = create_placeholder_frame(
                    f"CAMERA {self.source} ERROR",
                    str(e)[:45]
                )

            self.running = True
            self.thread = threading.Thread(
                target=self._reader_loop,
                daemon=True,
                name=f"CamReader-{self.source}"
            )
            self.thread.start()
            return True

    def _reader_loop(self):
        print(f"Camera reader thread started for source: {self.source}")
        frame_delay = 1.0 / max(1.0, self.fps)

        while self.running:
            if not self.cap or not self.cap.isOpened():
                # Provide heartbeat timestamp update on placeholder
                time.sleep(0.5)
                if not self.running:
                    break
                with self.lock:
                    self.frame = create_placeholder_frame(
                        f"CAMERA {self.source} STANDBY",
                        "Waiting for video input / signal"
                    )
                continue

            start_time = time.time()
            success = False
            frame = None

            with self.lock:
                if self.cap and self.cap.isOpened():
                    try:
                        success, frame = self.cap.read()
                    except Exception as e:
                        print(f"Frame read exception ({self.source}): {e}")
                        success = False
                        frame = None

            if success and frame is not None:
                with self.lock:
                    self.frame = frame.copy()

                if self.is_file_source:
                    elapsed = time.time() - start_time
                    sleep_time = max(0.005, frame_delay - elapsed)
                    time.sleep(sleep_time)
                else:
                    time.sleep(0.01)
            else:
                if self.is_file_source and self.running:
                    # Video reached end - safely seek back to beginning under lock
                    time.sleep(0.05)
                    with self.lock:
                        if self.cap and self.running:
                            try:
                                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                                ok, f = self.cap.read()
                                if ok and f is not None:
                                    self.frame = f.copy()
                                else:
                                    # Fallback: re-open file
                                    self.cap.release()
                                    self.cap = cv2.VideoCapture(str(self.parsed_source))
                            except Exception as seek_err:
                                print(f"Video loop reset error ({self.source}): {seek_err}")
                else:
                    time.sleep(0.05)

        print(f"Camera reader thread stopped for source: {self.source}")

    def get_frame(self):
        with self.lock:
            if self.frame is None:
                return create_placeholder_frame(f"CAMERA {self.source}", "Initializing...")
            return self.frame.copy()

    def stop(self):
        print(f"Stopping stream for source: {self.source}")
        self.running = False
        if self.thread and self.thread.is_alive():
            if threading.current_thread() != self.thread:
                self.thread.join(timeout=1.0)
        with self.lock:
            if self.cap is not None:
                try:
                    self.cap.release()
                except Exception as e:
                    print(f"Error releasing camera {self.source}: {e}")
                self.cap = None
            self.frame = None
        print(f"Stream stopped for source: {self.source}")

    def is_running(self):
        return self.running


class CameraService:
    """Multi-camera manager that orchestrates independent SingleCameraStream instances."""

    def __init__(self):
        self.streams = {}
        self.lock = threading.Lock()
        self.current_source = 0

    def _get_key(self, source):
        if source is None:
            return "0"
        return str(source).strip()

    def get_stream(self, source=0):
        key = self._get_key(source)
        with self.lock:
            if key not in self.streams:
                self.streams[key] = SingleCameraStream(source)
            return self.streams[key]

    def start(self, source=0):
        self.current_source = source
        stream = self.get_stream(source)
        return stream.start()

    def get_frame(self, source=0):
        stream = self.get_stream(source)
        if not stream.is_running():
            stream.start()
        return stream.get_frame()

    def stop(self, source=None):
        with self.lock:
            if source is None:
                for s in list(self.streams.values()):
                    s.stop()
                self.streams.clear()
            else:
                key = self._get_key(source)
                if key in self.streams:
                    self.streams[key].stop()
                    del self.streams[key]

    def is_running(self, source=None):
        if source is None:
            with self.lock:
                return any(s.is_running() for s in self.streams.values())
        key = self._get_key(source)
        with self.lock:
            if key in self.streams:
                return self.streams[key].is_running()
            return False


camera_service = CameraService()