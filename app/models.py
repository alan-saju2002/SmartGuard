from datetime import datetime

from flask_login import UserMixin

from app import db


# ============================================================
# USER MODEL
# ============================================================

class User(UserMixin, db.Model):

    __tablename__ = "user"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(100),
        nullable=False
    )

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False
    )

    password = db.Column(
        db.String(200),
        nullable=False
    )

    admin_location = db.Column(
        db.String(250),
        nullable=True,
        default="Central District, City Center"
    )

    # --------------------------------------------------------
    # USER -> CONTACTS
    # --------------------------------------------------------

    contacts = db.relationship(
        "Contact",
        backref="owner",
        lazy=True,
        cascade="all, delete-orphan"
    )

    # --------------------------------------------------------
    # USER -> CAMERAS
    # --------------------------------------------------------

    cameras = db.relationship(
        "Camera",
        backref="owner",
        lazy=True,
        cascade="all, delete-orphan"
    )


# ============================================================
# CONTACT MODEL
# ============================================================

class Contact(db.Model):

    __tablename__ = "contacts"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    name = db.Column(
        db.String(100),
        nullable=False
    )

    # Kept because the existing database requires this field.
    email = db.Column(
        db.String(120),
        nullable=False,
        default=""
    )

    phone = db.Column(
        db.String(30),
        nullable=False
    )

    active = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    relationship = db.Column(
        db.String(50),
        nullable=True
    )

    call_alert_enabled = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )


# ============================================================
# CAMERA MODEL
# ============================================================

class Camera(db.Model):

    __tablename__ = "cameras"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    # Owner of the camera
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    # Camera display name
    name = db.Column(
        db.String(100),
        nullable=False
    )

    # Physical location
    location = db.Column(
        db.String(150),
        nullable=True
    )

    # --------------------------------------------------------
    # CAMERA CONNECTION
    # --------------------------------------------------------

    # Examples:
    # webcam
    # ip_camera
    # esp32_cam
    camera_type = db.Column(
        db.String(50),
        nullable=False,
        default="webcam"
    )

    # For webcam:
    # 0
    #
    # For IP camera:
    # rtsp://...
    #
    # For ESP32-CAM:
    # http://...
    camera_url = db.Column(
        db.String(500),
        nullable=True
    )

    # --------------------------------------------------------
    # CAMERA STATUS
    # --------------------------------------------------------

    active = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    online = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    # --------------------------------------------------------
    # CAMERA -> FEATURES
    # --------------------------------------------------------

    features = db.relationship(
        "CameraFeature",
        backref="camera",
        uselist=False,
        cascade="all, delete-orphan"
    )

    # --------------------------------------------------------
    # CAMERA -> ALERTS
    # --------------------------------------------------------

    alerts = db.relationship(
        "Alert",
        backref="camera",
        lazy=True
    )


# ============================================================
# CAMERA FEATURE MODEL
# ============================================================

class CameraFeature(db.Model):

    __tablename__ = "camera_features"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    camera_id = db.Column(
        db.Integer,
        db.ForeignKey("cameras.id"),
        nullable=False,
        unique=True
    )

    # --------------------------------------------------------
    # AI DETECTION FEATURES
    # --------------------------------------------------------

    # YOLO person detection
    person_detection = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    # Fire / flame detection
    fire_detection = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    # Care / mobility monitoring
    movement_detection = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    # Elderly care / Sudden collapse & medical emergency detection
    elderly_care_detection = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    # Basic OpenCV motion detection
    motion_detection = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    # --------------------------------------------------------
    # RECORDING
    # --------------------------------------------------------

    recording_enabled = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    # --------------------------------------------------------
    # ALERTS
    # --------------------------------------------------------

    alert_enabled = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    # WhatsApp notification
    whatsapp_alert_enabled = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    # Phone call
    call_alert_enabled = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )


# ============================================================
# ALERT MODEL
# ============================================================

class Alert(db.Model):

    __tablename__ = "alerts"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    # --------------------------------------------------------
    # CAMERA WHICH GENERATED THE ALERT
    # --------------------------------------------------------

    camera_id = db.Column(
        db.Integer,
        db.ForeignKey("cameras.id"),
        nullable=True
    )

    # --------------------------------------------------------
    # TYPE OF DETECTION
    # --------------------------------------------------------

    # Examples:
    #
    # PERSON
    # FIRE
    # MOVEMENT
    # MOTION
    #
    alert_type = db.Column(
        db.String(50),
        nullable=True
    )

    # --------------------------------------------------------
    # EVIDENCE
    # --------------------------------------------------------

    image_path = db.Column(
        db.String(300),
        nullable=True
    )

    # Detection confidence
    confidence = db.Column(
        db.Float,
        nullable=True
    )

    # --------------------------------------------------------
    # STATUS
    # --------------------------------------------------------

    status = db.Column(
        db.String(50),
        default="New"
    )

    detected_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )