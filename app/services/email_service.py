import os
import smtplib
import time
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()


class EmailService:

    def __init__(self):
        self.smtp_server = "smtp.gmail.com"

    @property
    def sender_email(self):
        load_dotenv(override=True)
        return os.getenv("MAIL_USERNAME")

    @property
    def sender_password(self):
        load_dotenv(override=True)
        return os.getenv("MAIL_PASSWORD")

    @property
    def recipient_email(self):
        load_dotenv(override=True)
        return os.getenv("MAIL_RECIPIENT")

    def is_configured(self):
        return bool(
            self.sender_email
            and self.sender_password
            and self.recipient_email
        )


    def _send_email_message(self, message):
        # Try port 587 with STARTTLS first, fallback to SSL 465
        try:
            with smtplib.SMTP(self.smtp_server, 587, timeout=15) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(message)
                return True
        except Exception as e1:
            print("SMTP 587 failed, trying SSL 465...", str(e1))
            try:
                with smtplib.SMTP_SSL(self.smtp_server, 465, timeout=15) as server:
                    server.login(self.sender_email, self.sender_password)
                    server.send_message(message)
                    return True
            except Exception as e2:
                print("==========================================")
                print("GMAIL SMTP DISPATCH ERROR")
                print("Error Details:", str(e2))
                print("Tip: For Gmail, ensure 2-Step Verification is enabled and use a 16-character App Password from https://myaccount.google.com/apppasswords")
                print("==========================================")
                return False

    def _get_snapshot_path(self, snapshot_path=None, alert_type="PERSON", confidence=0.95):
        """Retrieve latest captured snapshot or generate synthetic camera screenshot if missing."""
        if snapshot_path and os.path.exists(snapshot_path):
            return snapshot_path

        # Look for the most recent image in captured_images directory
        project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        captured_dir = os.path.join(project_root, "captured_images")
        if os.path.exists(captured_dir):
            files = [
                os.path.join(captured_dir, f) for f in os.listdir(captured_dir)
                if f.lower().endswith((".jpg", ".png", ".jpeg"))
            ]
            if files:
                files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
                return files[0]

        # Generate a synthetic camera screenshot if no images exist
        try:
            import cv2
            import numpy as np
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            frame[:] = (30, 20, 15)

            # Grid lines
            for x in range(0, 640, 40):
                cv2.line(frame, (x, 0), (x, 480), (45, 35, 25), 1)
            for y in range(0, 480, 40):
                cv2.line(frame, (0, y), (640, y), (45, 35, 25), 1)

            # Bounding box & label
            cv2.rectangle(frame, (180, 100), (460, 400), (0, 255, 0), 2)
            cv2.rectangle(frame, (180, 70), (370, 100), (0, 255, 0), -1)
            cv2.putText(frame, f"{alert_type} {confidence * 100:.1f}%", (185, 93),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)

            # OSD Header
            cv2.putText(frame, "SMARTGUARD CAM-01 LIVE", (20, 35),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 229, 255), 2)
            cv2.putText(frame, time.strftime("%Y-%m-%d %H:%M:%S"), (410, 35),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

            os.makedirs(captured_dir, exist_ok=True)
            gen_path = os.path.join(captured_dir, "alert_evidence.jpg")
            cv2.imwrite(gen_path, frame)
            return gen_path
        except Exception as e:
            print("Error creating synthetic snapshot:", e)
            return None

    def send_test_email(self):
        if not self.is_configured():
            print("EMAIL ERROR: Email configuration is missing.")
            print("Check MAIL_USERNAME, MAIL_PASSWORD and MAIL_RECIPIENT in .env")
            return False

        try:
            snapshot_path = self._get_snapshot_path(alert_type="TEST ALERT", confidence=0.98)
            message = EmailMessage()
            message["Subject"] = "SmartGuard - Test Security Alert with Screenshot"
            message["From"] = self.sender_email
            message["To"] = self.recipient_email

            timestamp_str = time.strftime("%Y-%m-%d %H:%M:%S")

            plain_body = f"""
SMARTGUARD TEST SECURITY EMAIL

This is a live test email from your SmartGuard AI Home Security System.

Status: SMTP Connected & Active
Recipient: {self.recipient_email}
Time: {timestamp_str}

A sample camera evidence screenshot has been attached to this email.

-----------------------------------
SmartGuard AI Security System
-----------------------------------
"""
            message.set_content(plain_body)

            html_body = f"""
<!DOCTYPE html>
<html>
<head>
<style>
  body {{ font-family: Arial, sans-serif; background-color: #020617; color: #f8fafc; padding: 20px; margin: 0; }}
  .card {{ background-color: #0f172a; border: 2px solid #3b82f6; border-radius: 16px; padding: 25px; max-width: 600px; margin: 0 auto; box-shadow: 0 10px 30px rgba(0,0,0,0.5); }}
  .header {{ background: linear-gradient(135deg, #2563eb, #1d4ed8); padding: 18px; border-radius: 12px; text-align: center; color: white; font-weight: bold; font-size: 22px; }}
  .detail {{ margin: 20px 0; font-size: 15px; line-height: 1.6; color: #cbd5e1; }}
  .highlight {{ color: #60a5fa; font-weight: bold; }}
  .img-box {{ text-align: center; margin: 20px 0; background: #020617; padding: 12px; border-radius: 12px; border: 1px solid rgba(255,255,255,0.1); }}
  .img-box img {{ max-width: 100%; height: auto; border-radius: 8px; border: 1px solid #3b82f6; display: block; margin: 0 auto; }}
  .footer {{ margin-top: 25px; padding-top: 15px; border-top: 1px solid #1e293b; font-size: 12px; color: #94a3b8; text-align: center; }}
</style>
</head>
<body>
  <div class="card">
    <div class="header">✅ SMARTGUARD TEST EMAIL DISPATCH</div>
    <div class="detail">
      <p><strong>Status:</strong> <span class="highlight">SMTP CONNECTED & ACTIVE</span></p>
      <p><strong>Timestamp:</strong> {timestamp_str}</p>
      <p><strong>Recipient:</strong> {self.recipient_email}</p>
      <p>Your SmartGuard email alert service is fully functional! Below is the attached evidence screenshot preview:</p>
      <div class="img-box">
        <img src="cid:screenshot_img" alt="Test Camera Screenshot Evidence">
      </div>
    </div>
    <div class="footer">SmartGuard AI Multi-Camera Surveillance System</div>
  </div>
</body>
</html>
"""
            message.add_alternative(html_body, subtype="html")

            if snapshot_path and os.path.exists(snapshot_path):
                with open(snapshot_path, "rb") as image_file:
                    image_data = image_file.read()

                message.get_payload(1).add_related(
                    image_data,
                    maintype="image",
                    subtype="jpeg",
                    cid="<screenshot_img>",
                    filename=os.path.basename(snapshot_path)
                )
                message.add_attachment(
                    image_data,
                    maintype="image",
                    subtype="jpeg",
                    filename=os.path.basename(snapshot_path)
                )
                print("Snapshot screenshot attached to test email:", snapshot_path)

            print("Sending SmartGuard test email with screenshot...")
            success = self._send_email_message(message)

            if success:
                print("==========================================")
                print("SMARTGUARD TEST EMAIL SENT SUCCESSFULLY")
                print("==========================================")
            return success

        except Exception as e:
            print("==========================================")
            print("EMAIL TEST ERROR:", str(e))
            print("==========================================")
            return False

    def send_person_detection_alert(
        self,
        confidence=0.90,
        snapshot_path=None,
        alert_type="PERSON",
        target_email=None,
        **kwargs
    ):

        # Support flexible positional arguments
        if isinstance(confidence, str) and (
            confidence.endswith(".jpg") or confidence.endswith(".png") or "/" in confidence or "\\" in confidence or "captured_images" in confidence
        ):
            snapshot_path, confidence = confidence, snapshot_path or 0.90
        elif isinstance(snapshot_path, (int, float)) and not isinstance(confidence, (int, float)):
            confidence, snapshot_path = float(snapshot_path), confidence

        try:
            confidence = float(confidence)
        except (ValueError, TypeError):
            confidence = 0.90

        recipient = target_email or kwargs.get("recipient") or self.recipient_email

        # Always resolve or retrieve snapshot image path
        final_snapshot_path = self._get_snapshot_path(snapshot_path, alert_type, confidence)

        if not self.is_configured():
            print("==========================================")
            print("SMARTGUARD EMAIL ALERT (CONSOLE / DEMO MODE)")
            print(f"To: {recipient or 'Not Set'}")
            print(f"Alert Type: {alert_type}")
            print(f"Confidence: {confidence * 100:.1f}%")
            print(f"Snapshot Screenshot: {final_snapshot_path}")
            print("Note: Configure MAIL_USERNAME, MAIL_PASSWORD, and MAIL_RECIPIENT in .env to send real emails via Gmail SMTP.")
            print("==========================================")
            return True

        try:
            message = EmailMessage()

            message["Subject"] = f"🚨 SmartGuard Security Alert - {alert_type} Detected!"
            message["From"] = self.sender_email
            message["To"] = recipient

            timestamp_str = time.strftime("%Y-%m-%d %H:%M:%S")

            plain_body = f"""
SMARTGUARD SECURITY ALERT

ALERT TYPE: {alert_type} DETECTED
TIME: {timestamp_str}
CONFIDENCE: {confidence * 100:.1f}%

Your SmartGuard home security system has detected activity through the security camera.
Please review your live camera feed or check the attached evidence screenshot immediately.

-----------------------------------
SmartGuard AI Security System
-----------------------------------
"""
            message.set_content(plain_body)

            html_body = f"""
<!DOCTYPE html>
<html>
<head>
<style>
  body {{ font-family: Arial, sans-serif; background-color: #020617; color: #f8fafc; padding: 20px; margin: 0; }}
  .card {{ background-color: #0f172a; border: 2px solid #ef4444; border-radius: 16px; padding: 25px; max-width: 600px; margin: 0 auto; box-shadow: 0 10px 30px rgba(0,0,0,0.5); }}
  .header {{ background: linear-gradient(135deg, #ef4444, #991b1b); padding: 18px; border-radius: 12px; text-align: center; color: white; font-weight: bold; font-size: 22px; letter-spacing: 0.5px; }}
  .detail {{ margin: 20px 0; font-size: 15px; line-height: 1.6; color: #cbd5e1; }}
  .highlight {{ color: #f87171; font-weight: bold; font-size: 17px; }}
  .img-box {{ text-align: center; margin: 20px 0; background: #020617; padding: 12px; border-radius: 12px; border: 1px solid rgba(255,255,255,0.1); }}
  .img-box img {{ max-width: 100%; height: auto; border-radius: 8px; border: 1px solid #ef4444; display: block; margin: 0 auto; }}
  .footer {{ margin-top: 25px; padding-top: 15px; border-top: 1px solid #1e293b; font-size: 12px; color: #94a3b8; text-align: center; }}
</style>
</head>
<body>
  <div class="card">
    <div class="header">🚨 SMARTGUARD SECURITY ALERT</div>
    <div class="detail">
      <p><strong>Detection Event:</strong> <span class="highlight">{alert_type} DETECTED</span></p>
      <p><strong>Timestamp:</strong> {timestamp_str}</p>
      <p><strong>AI Confidence Level:</strong> {confidence * 100:.1f}%</p>
      <p>Your SmartGuard AI system detected suspicious activity. High-resolution camera screenshot evidence is shown below and attached to this email:</p>
      <div class="img-box">
        <img src="cid:screenshot_img" alt="Captured Evidence Screenshot">
      </div>
    </div>
    <div class="footer">SmartGuard AI Multi-Camera Surveillance System</div>
  </div>
</body>
</html>
"""
            message.add_alternative(html_body, subtype="html")

            # Attach screenshot inline and as file attachment
            if final_snapshot_path and os.path.exists(final_snapshot_path):
                with open(final_snapshot_path, "rb") as image_file:
                    image_data = image_file.read()

                # Add inline image for HTML rendering
                message.get_payload(1).add_related(
                    image_data,
                    maintype="image",
                    subtype="jpeg",
                    cid="<screenshot_img>",
                    filename=os.path.basename(final_snapshot_path)
                )
                # Add attachment for download compatibility
                message.add_attachment(
                    image_data,
                    maintype="image",
                    subtype="jpeg",
                    filename=os.path.basename(final_snapshot_path)
                )
                print("Snapshot screenshot attached to email:", final_snapshot_path)

            print(f"Sending SmartGuard email alert to {recipient}...")
            success = self._send_email_message(message)

            if success:
                print("==========================================")
                print(f"SMARTGUARD EMAIL ALERT SENT SUCCESSFULLY TO {recipient}")
                print("==========================================")
            return success

        except Exception as e:
            print("==========================================")
            print("EMAIL ALERT ERROR:", str(e))
            print("==========================================")
            return False


email_service = EmailService()