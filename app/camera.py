import cv2
import time
import os
import numpy as np
import threading

from flask import has_app_context, current_app

from app import db
from app.models import Contact, Alert, Camera, CameraFeature
from app.services.camera_service import camera_service
from app.services.detector_service import detector_service
from app.services.call_service import call_service
from app.services.whatsapp_service import whatsapp_service
from app.email_service import email_service

from app.control_state import (
    is_home_mode,
    is_camera_on,
    is_alert_on,
    set_camera_on,
    set_camera_off,
    set_alert_on,
    set_alert_off
)


# ============================================================
# GLOBAL CAMERA STATE
# ============================================================

camera_started = False


# ============================================================
# START CAMERA
# ============================================================

def start_camera(camera_source=0):

    global camera_started

    try:
        success = camera_service.start(camera_source)
        if success:
            camera_started = True
            set_camera_on()
            set_alert_on()
            print("=" * 60, flush=True)
            print(f"CAMERA STARTED (Source: {camera_source})", flush=True)
            print("=" * 60, flush=True)
            return True
        else:
            return False
    except Exception as e:
        print("Camera start error:", e)
        return False


# ============================================================
# STOP CAMERA
# ============================================================

def stop_camera(camera_source=None):

    global camera_started

    try:
        camera_service.stop(camera_source)
    except Exception as e:
        print("Camera stop error:", e)

    if camera_source is None or not camera_service.is_running():
        camera_started = False
        set_camera_off()

    print("=" * 60)
    print(f"CAMERA STOPPED (Source: {camera_source if camera_source is not None else 'ALL'})")
    print("=" * 60)


# ============================================================
# ASYNC ALERT DISPATCHER THREAD
# ============================================================

def _async_alert_dispatcher(app_obj, snapshot_path, confidence, camera_id, alert_type_str, should_call, should_wa_email):
    """Offload DB saving and notification dispatching to background thread so live streaming is never interrupted."""
    def run():
        target_app = app_obj
        if not target_app:
            try:
                if has_app_context():
                    target_app = current_app._get_current_object()
            except Exception:
                pass
        if not target_app:
            try:
                from app import create_app
                target_app = create_app()
            except Exception:
                pass

        if target_app:
            with target_app.app_context():
                try:
                    save_alert(snapshot_path, confidence, camera_id=camera_id, alert_type=alert_type_str)
                    if should_call:
                        try:
                            send_call_alerts()
                        except Exception as e_call:
                            print("Call alert dispatch error:", e_call, flush=True)
                    if should_wa_email:
                        try:
                            send_whatsapp_alerts(confidence, snapshot_path, alert_type=alert_type_str)
                        except Exception as e_wa:
                            print("WhatsApp alert dispatch error:", e_wa, flush=True)
                        try:
                            send_email_alerts(confidence, snapshot_path, alert_type=alert_type_str)
                        except Exception as e_mail:
                            print("Email alert dispatch error:", e_mail, flush=True)
                except Exception as e:
                    print("Async alert dispatch error:", e, flush=True)
        else:
            try:
                if should_wa_email:
                    send_whatsapp_alerts(confidence, snapshot_path, alert_type=alert_type_str)
                    send_email_alerts(confidence, snapshot_path, alert_type=alert_type_str)
            except Exception as e:
                print("Async alert dispatch error:", e, flush=True)

    t = threading.Thread(target=run, daemon=True)
    t.start()


# ============================================================
# GENERATE LIVE CAMERA FRAMES
# ============================================================

def generate_frames(camera_id=None):

    last_call = 0
    last_whatsapp = 0
    last_snapshot = 0

    call_cooldown = 60
    whatsapp_cooldown = 60
    snapshot_cooldown = 5.0  # Take snapshot every 5 seconds during active detection

    active_camera = None
    feature_config = None
    camera_source = 0

    app_obj = None
    # Fetch camera config from DB if Flask app context exists
    if has_app_context():
        try:
            app_obj = current_app._get_current_object()
        except Exception:
            pass

        try:
            if camera_id:
                active_camera = Camera.query.get(camera_id)
            else:
                active_camera = Camera.query.filter_by(active=True).first()

            if active_camera:
                feature_config = active_camera.features
                if active_camera.camera_url is not None and str(active_camera.camera_url).strip() != "":
                    camera_source = active_camera.camera_url
        except Exception as e:
            print("Error loading camera config in stream:", e)

    start_camera(camera_source)

    try:
        while True:

            if is_home_mode():
                frame = create_camera_off_frame("HOME MODE - CAMERA OFF")
                success, buffer = cv2.imencode(".jpg", frame)
                if success:
                    yield (b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + buffer.tobytes() + b"\r\n")
                time.sleep(0.5)
                continue

            if not is_camera_on():
                frame = create_camera_off_frame("CAMERA OFF")
                success, buffer = cv2.imencode(".jpg", frame)
                if success:
                    yield (b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + buffer.tobytes() + b"\r\n")
                time.sleep(0.5)
                continue

            frame = camera_service.get_frame(camera_source)

            if frame is None:
                time.sleep(0.03)
                continue

            # Process frame with AI multi-detector
            try:
                detected_types, confidence, processed_frame = detector_service.process_frame(frame, feature_config)
            except Exception as e:
                print("Detection processing error:", e)
                detected_types = []
                confidence = 0.0
                processed_frame = frame

            # Check if any detection occurred
            if detected_types:
                detection_label = " | ".join(detected_types) + " DETECTED"
                cv2.putText(processed_frame, detection_label, (20, 40),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2)

                alerts_allowed = True
                if feature_config:
                    alerts_allowed = getattr(feature_config, "alert_enabled", True)
                if is_home_mode():
                    alerts_allowed = False

                if alerts_allowed:
                    current_time = time.time()
                    
                    # Take snapshot and dispatch alert at 5-second interval
                    if current_time - last_snapshot >= snapshot_cooldown:
                        snapshot_path = save_snapshot(processed_frame)
                        alert_type_str = detected_types[0] if detected_types else "PERSON"
                        last_snapshot = current_time

                        should_call = False
                        call_enabled = getattr(feature_config, "call_alert_enabled", True) if feature_config else True
                        if call_enabled and (current_time - last_call >= call_cooldown):
                            should_call = True
                            last_call = current_time

                        should_wa_email = False
                        wa_enabled = getattr(feature_config, "whatsapp_alert_enabled", True) if feature_config else True
                        whatsapp_cooldown = 15  # 15s cooldown for fast responsive real-time alerts
                        if wa_enabled and (current_time - last_whatsapp >= whatsapp_cooldown):
                            should_wa_email = True
                            last_whatsapp = current_time

                        print(f"[LIVE DETECTION] {alert_type_str} detected ({round(confidence*100, 1)}%)! Snapshot: {snapshot_path} | Dispatching: should_wa_email={should_wa_email}", flush=True)

                        _async_alert_dispatcher(
                            app_obj=app_obj,
                            snapshot_path=snapshot_path,
                            confidence=confidence,
                            camera_id=active_camera.id if active_camera else None,
                            alert_type_str=alert_type_str,
                            should_call=should_call,
                            should_wa_email=should_wa_email
                        )
                else:
                    cv2.putText(processed_frame, "ALERTS DISABLED", (20, 75),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 165, 255), 2)
            else:
                cv2.putText(processed_frame, "MONITORING ACTIVE", (20, 40),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

            success, buffer = cv2.imencode(".jpg", processed_frame)
            if not success:
                continue

            yield (b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + buffer.tobytes() + b"\r\n")

    except (GeneratorExit, ConnectionResetError, BrokenPipeError):
        pass
    except Exception as e:
        print(f"Stream exception for source {camera_source}: {e}")


# ============================================================
# CREATE CAMERA OFF SCREEN
# ============================================================

def create_camera_off_frame(message):

    frame = np.zeros(
        (480, 640, 3),
        dtype="uint8"
    )

    cv2.putText(
        frame,
        message,
        (110, 225),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.9,
        (255, 255, 255),
        2
    )

    cv2.putText(
        frame,
        "Enable camera from Control Centre",
        (105, 270),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (180, 180, 180),
        2
    )

    return frame


# ============================================================
# SAVE SNAPSHOT
# ============================================================

def save_snapshot(frame):

    folder = "captured_images"

    os.makedirs(
        folder,
        exist_ok=True
    )

    filename = (
        time.strftime(
            "%Y%m%d_%H%M%S"
        )
        + ".jpg"
    )

    filepath = os.path.join(
        folder,
        filename
    )

    success = cv2.imwrite(
        filepath,
        frame
    )

    if success:
        print("Snapshot saved:", filepath)
    else:
        print("ERROR: Could not save snapshot:", filepath)

    return filepath


# ============================================================
# SAVE ALERT TO DATABASE
# ============================================================

def save_alert(
    image_path,
    confidence,
    camera_id=None,
    alert_type="PERSON"
):

    if not has_app_context():
        print("No Flask context available for database alert.")
        return

    try:
        alert = Alert(
            camera_id=camera_id,
            alert_type=alert_type,
            image_path=image_path,
            confidence=confidence,
            status="New"
        )

        db.session.add(alert)
        db.session.commit()

        print(f"Alert ({alert_type}) saved to database for camera_id={camera_id}.")

    except Exception as e:
        db.session.rollback()
        print("Alert database error:", e)


# ============================================================
# SEND CALL ALERTS
# ============================================================

def send_call_alerts():

    if not has_app_context():
        print("No Flask context available for contacts.")
        return

    try:
        contacts = Contact.query.filter_by(
            call_alert_enabled=True
        ).all()

        if not contacts:
            print("No contacts have Call Alert enabled.")
            return

        print("=" * 60)
        print("SMARTGUARD CALL ALERT")
        print("=" * 60)

        for contact in contacts:
            if not contact.phone:
                continue

            print("Calling:", contact.name, contact.phone)
            call_service.make_call_async(
                contact.phone,
                contact.name
            )

        print("=" * 60)

    except Exception as e:
        print("Call alert error:", e)


# ============================================================
# SEND WHATSAPP ALERTS WITH PHOTO
# ============================================================

def send_whatsapp_alerts(
    confidence,
    snapshot_path,
    alert_type="PERSON"
):
    if not snapshot_path or not os.path.exists(snapshot_path):
        print("WhatsApp alert cancelled: snapshot does not exist.")
        return

    try:
        # Collect unique cleaned phone numbers -> contact display name
        target_recipients = {}

        # 1. Admin / default recipient from .env if configured
        env_phone = os.getenv("WHATSAPP_PHONE", "919744018162")
        clean_env = whatsapp_service.clean_phone_number(env_phone)
        if clean_env:
            target_recipients[clean_env] = "Admin / Owner"

        # 2. Add numbers of all saved contacts from Database
        if has_app_context():
            try:
                # Query all active contacts or all contacts
                contacts = Contact.query.all()
                for c in contacts:
                    if c.phone and str(c.phone).strip():
                        c_clean = whatsapp_service.clean_phone_number(c.phone)
                        if c_clean:
                            target_recipients[c_clean] = c.name or f"Contact {c_clean}"
            except Exception as db_err:
                print("Error querying saved contacts for WhatsApp alert:", db_err)

        if not target_recipients:
            print("No valid WhatsApp recipients found in contacts or .env.")
            return

        print("=" * 60, flush=True)
        print(f"SMARTGUARD WHATSAPP PHOTO ALERT ({alert_type})", flush=True)
        print("=" * 60, flush=True)
        print("Snapshot:", snapshot_path, flush=True)
        print("Confidence:", round(confidence * 100, 2), "%", flush=True)
        print(f"Unique recipient(s) to notify: {list(target_recipients.keys())}", flush=True)

        for phone_num, name in target_recipients.items():
            print(f"Sending WhatsApp alert to: {name} ({phone_num})", flush=True)
            if "ELDERLY" in alert_type.upper() or "COLLAPSE" in alert_type.upper() or "FALL" in alert_type.upper():
                success = whatsapp_service.send_elderly_medical_alert(
                    phone_num,
                    snapshot_path,
                    confidence,
                    alert_type=alert_type
                )
            else:
                success = whatsapp_service.send_person_detection_alert(
                    phone_num,
                    snapshot_path,
                    confidence
                )

            if success:
                print(f"[SUCCESS] WhatsApp photo alert sent to: {name} ({phone_num})", flush=True)
            else:
                print(f"[FAIL] WhatsApp photo alert failed for: {name} ({phone_num})", flush=True)

        print("=" * 60, flush=True)

    except Exception as e:
        print("WhatsApp photo alert error:", e)


# ============================================================
# SEND EMAIL ALERTS WITH PHOTO TO ALL SAVED CONTACTS
# ============================================================

def send_email_alerts(
    confidence,
    snapshot_path,
    alert_type="PERSON"
):
    try:
        print("=" * 60)
        print(f"SMARTGUARD EMAIL ALERT ({alert_type}) WITH SCREENSHOT")
        print("=" * 60)

        recipients = set()

        # 1. Add admin recipient from .env if configured
        if email_service.recipient_email and email_service.recipient_email.strip():
            recipients.add(email_service.recipient_email.strip())

        # 2. Add email addresses of all saved contacts from Database
        if has_app_context():
            try:
                contacts = Contact.query.all()
                for contact in contacts:
                    if contact.email and contact.email.strip():
                        recipients.add(contact.email.strip())
            except Exception as db_err:
                print("Error querying saved contacts for email alert:", db_err)

        if not recipients:
            print("No email recipients found in saved contacts or .env file.")
            print("==========================================")
            return

        print(f"Dispatching automatic email alerts to {len(recipients)} recipient(s): {list(recipients)}")

        for recipient in recipients:
            print(f"Sending alert screenshot to saved contact: {recipient}...")
            success = email_service.send_person_detection_alert(
                confidence=confidence,
                snapshot_path=snapshot_path,
                alert_type=alert_type,
                target_email=recipient
            )
            if success:
                print(f"✅ Email alert sent successfully to: {recipient}")
            else:
                print(f"❌ Email alert failed for: {recipient}")

        print("=" * 60)

    except Exception as e:
        print("Email alert dispatch error:", e)

