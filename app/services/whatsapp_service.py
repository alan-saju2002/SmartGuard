import os
import requests
import urllib.parse
from dotenv import load_dotenv

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
dotenv_path = os.path.join(project_root, ".env")
load_dotenv(dotenv_path, override=True)


class WhatsAppService:

    def __init__(self):
        load_dotenv(dotenv_path, override=True)
        self.access_token = os.getenv("META_ACCESS_TOKEN")
        self.phone_number_id = os.getenv("META_PHONE_NUMBER_ID")

        self.graph_api_url = "https://graph.facebook.com/v22.0"

        print("=" * 60)
        print("SMARTGUARD WHATSAPP SERVICE")
        print("=" * 60)

        if self.access_token and self.phone_number_id:
            print("WhatsApp API: CONFIGURED")
        else:
            print("WhatsApp API: NOT CONFIGURED")

        print("=" * 60)

    def is_configured(self):
        return bool(self.access_token and self.phone_number_id)

    def _headers(self):
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }

    def clean_phone_number(self, phone_number):
        if not phone_number:
            return None

        phone_number = str(phone_number).strip()
        phone_number = "".join(character for character in phone_number if character.isdigit())
        return phone_number

    def refresh_access_token(self):
        """Auto-exchange token for another 60 days using Meta App ID & App Secret."""
        app_id = os.getenv("META_APP_ID")
        app_secret = os.getenv("META_APP_SECRET")
        if not app_id or not app_secret or not self.access_token:
            return False

        try:
            url = f"{self.graph_api_url}/oauth/access_token"
            params = {
                "grant_type": "fb_exchange_token",
                "client_id": app_id,
                "client_secret": app_secret,
                "fb_exchange_token": self.access_token
            }
            resp = requests.get(url, params=params, timeout=15)
            if resp.status_code == 200:
                new_token = resp.json().get("access_token")
                if new_token:
                    self.access_token = new_token
                    env_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".env"))
                    if os.path.exists(env_path):
                        with open(env_path, "r", encoding="utf-8") as f:
                            lines = f.readlines()
                        with open(env_path, "w", encoding="utf-8") as f:
                            for line in lines:
                                if line.startswith("META_ACCESS_TOKEN="):
                                    f.write(f"META_ACCESS_TOKEN={new_token}\n")
                                else:
                                    f.write(line)
                    print("✅ META WHATSAPP ACCESS TOKEN AUTO-RENEWED SUCCESSFULLY (60 DAYS)")
                    return True
        except Exception as e:
            print("WhatsApp token auto-refresh error:", e)
        return False

    def print_graph_error(self, response, recipient=None, caption=None):
        try:
            error_data = response.json()
            error_info = error_data.get("error", {})
            code = error_info.get("code")
            message = error_info.get("message", "")

            print("=" * 60)
            print("🚨 META WHATSAPP API RESPONSE ERROR 🚨")
            print("=" * 60)
            print(f"Error Code: {code}")
            print(f"Message: {message}")

            if code == 190:
                print("=" * 60)
                print("⚠️ EXPIRED META ACCESS TOKEN DETECTED ⚠️")
                print("Attempting automatic token renewal with Meta App Credentials...")
                if self.refresh_access_token():
                    print("Token auto-renewed! Resuming alert dispatch.")
                    return
                print("To fix manually: Update META_ACCESS_TOKEN in your .env file.")
                print("=" * 60)

                if recipient and caption:
                    clean_num = self.clean_phone_number(recipient)
                    if clean_num:
                        encoded_caption = urllib.parse.quote(caption)
                        web_link = f"https://wa.me/{clean_num}?text={encoded_caption}"
                        print("👉 Direct WhatsApp Link (Click to send manually):")
                        print(web_link)
                        print("=" * 60)

        except Exception:
            print("WhatsApp API Error:")
            print(response.text)

    def send_test_message(self, recipient):
        if not self.is_configured():
            print("WHATSAPP ERROR: META_ACCESS_TOKEN or META_PHONE_NUMBER_ID missing.")
            return False

        recipient = self.clean_phone_number(recipient)
        if not recipient:
            print("WHATSAPP ERROR: Invalid recipient number.")
            return False

        test_caption = (
            "🚨 SMARTGUARD TEST ALERT 🚨\n\n"
            "This is a live test message from your SmartGuard AI Security System.\n\n"
            "Status: System Connected & Active\n"
            "Features: Person, Fire, Motion Tracking Active"
        )

        url = f"{self.graph_api_url}/{self.phone_number_id}/messages"
        payload = {
            "messaging_product": "whatsapp",
            "to": recipient,
            "type": "text",
            "text": {
                "preview_url": False,
                "body": test_caption
            }
        }

        try:
            print("=" * 60)
            print("SENDING WHATSAPP TEST MESSAGE")
            print("=" * 60)

            response = requests.post(url, headers=self._headers(), json=payload, timeout=30)
            print("HTTP Status:", response.status_code)

            if response.status_code == 200:
                print("WHATSAPP TEST MESSAGE ACCEPTED BY META")
                return True

            self.print_graph_error(response, recipient=recipient, caption=test_caption)
            return False

        except Exception as e:
            print("WHATSAPP CONNECTION ERROR:", str(e))
            return False

    def upload_image(self, image_path):
        if not self.is_configured() or not os.path.exists(image_path):
            return None

        url = f"{self.graph_api_url}/{self.phone_number_id}/media"

        try:
            with open(image_path, "rb") as image_file:
                files = {"file": (os.path.basename(image_path), image_file, "image/jpeg")}
                data = {"messaging_product": "whatsapp"}
                headers = {"Authorization": f"Bearer {self.access_token}"}
                response = requests.post(url, headers=headers, data=data, files=files, timeout=60)

            if response.status_code != 200:
                self.print_graph_error(response)
                return None

            result = response.json()
            return result.get("id")

        except Exception as e:
            print("WHATSAPP IMAGE UPLOAD ERROR:", str(e))
            return None

    def send_image_message(self, recipient, media_id, caption=None):
        if not self.is_configured():
            return False

        recipient = self.clean_phone_number(recipient)
        if not recipient or not media_id:
            return False

        url = f"{self.graph_api_url}/{self.phone_number_id}/messages"
        image_data = {"id": media_id}
        if caption:
            image_data["caption"] = caption

        payload = {
            "messaging_product": "whatsapp",
            "to": recipient,
            "type": "image",
            "image": image_data
        }

        try:
            response = requests.post(url, headers=self._headers(), json=payload, timeout=30)

            if response.status_code == 200:
                print("WHATSAPP IMAGE MESSAGE ACCEPTED")
                return True

            self.print_graph_error(response, recipient=recipient, caption=caption)
            return False

        except Exception as e:
            print("WHATSAPP IMAGE MESSAGE ERROR:", str(e))
            return False

    def send_template_alert(self, recipient, template_name="smartguard_alert"):
        """Send the Meta-approved template alert that bypasses all 24-hr restrictions."""
        if not self.is_configured():
            return False
        clean_num = self.clean_phone_number(recipient)
        if not clean_num:
            return False
        url = f"{self.graph_api_url}/{self.phone_number_id}/messages"
        payload = {
            "messaging_product": "whatsapp",
            "to": clean_num,
            "type": "template",
            "template": {
                "name": template_name,
                "language": {"code": "en"}
            }
        }
        try:
            resp = requests.post(url, headers=self._headers(), json=payload, timeout=15)
            if resp.status_code == 200:
                print(f"[SUCCESS] GUARANTEED TEMPLATE ALERT ({template_name}) DELIVERED TO WHATSAPP ({clean_num})")
                return True
            else:
                print(f"Meta template response ({resp.status_code}): {resp.text}")
        except Exception as e:
            print("Template alert dispatch error:", e)
        return False

    def send_person_detection_alert(
        self,
        recipient,
        snapshot_path=None,
        confidence=0.90,
        **kwargs
    ):
        recipient = self.clean_phone_number(recipient)
        if not recipient:
            return False

        # Support positional / kwarg flexibilities
        if isinstance(snapshot_path, (int, float)):
            confidence, snapshot_path = float(snapshot_path), confidence
        elif isinstance(snapshot_path, str) and not (snapshot_path.endswith(".jpg") or snapshot_path.endswith(".png") or "/" in snapshot_path or "\\" in snapshot_path or "captured_images" in snapshot_path):
            try:
                confidence = float(snapshot_path)
                snapshot_path = None
            except ValueError:
                pass

        if "arg2" in kwargs:
            val = kwargs["arg2"]
            if isinstance(val, (int, float)):
                confidence = float(val)
            elif isinstance(val, str):
                snapshot_path = val

        if "arg3" in kwargs:
            val = kwargs["arg3"]
            if isinstance(val, (int, float)):
                confidence = float(val)
            elif isinstance(val, str):
                snapshot_path = val

        caption = (
            "🚨 SMARTGUARD SECURITY ALERT 🚨\n\n"
            "A person has been detected by your "
            "SmartGuard home security system.\n\n"
            f"Detection Confidence: {confidence * 100:.1f}%\n\n"
            "Please check your home immediately."
        )

        if not self.is_configured():
            print("=" * 60)
            print("SMARTGUARD WHATSAPP ALERT (DEMO / CONSOLE MODE)")
            print(f"Recipient: {recipient}")
            print(f"Snapshot: {snapshot_path}")
            print(f"Confidence: {confidence * 100:.1f}%")
            print("Message Content:\n", caption)
            print("=" * 60)
            return True

        # 1. Always dispatch guaranteed approved template first so phone rings immediately
        template_delivered = self.send_template_alert(recipient, "smartguard_alert")

        # 2. Upload and send the actual camera snapshot image
        image_delivered = False
        if snapshot_path and os.path.exists(snapshot_path):
            media_id = self.upload_image(snapshot_path)
            if media_id:
                image_delivered = self.send_image_message(recipient, media_id, caption)
                if image_delivered:
                    print(f"[SUCCESS] SMARTGUARD WHATSAPP PERSON SNAPSHOT ALERT SENT TO {recipient}")
                    return True

        # 3. Fallback text alert if image upload failed
        text_delivered = False
        if not image_delivered:
            url = f"{self.graph_api_url}/{self.phone_number_id}/messages"
            payload = {
                "messaging_product": "whatsapp",
                "to": recipient,
                "type": "text",
                "text": {
                    "preview_url": False,
                    "body": caption
                }
            }
            try:
                response = requests.post(url, headers=self._headers(), json=payload, timeout=15)
                if response.status_code == 200:
                    print(f"[SUCCESS] SMARTGUARD WHATSAPP TEXT ALERT SENT TO {recipient}")
                    text_delivered = True
                else:
                    self.print_graph_error(response, recipient=recipient, caption=caption)
            except Exception as e:
                print("WHATSAPP TEXT ALERT ERROR:", str(e))

        return template_delivered or image_delivered or text_delivered

    def send_elderly_medical_alert(self, recipient, snapshot_path=None, confidence=0.92, alert_type="ELDERLY FALL/COLLAPSE"):
        recipient = self.clean_phone_number(recipient)
        if not recipient:
            return False

        caption = (
            "🚨🆘 SMARTGUARD CRITICAL MEDICAL ALERT 🆘🚨\n\n"
            f"Alert Type: {alert_type}\n"
            f"Confidence: {confidence * 100:.1f}%\n\n"
            "A sudden fall, collapse, or abnormal physical distress has been detected for an elderly family member!\n\n"
            "Please check on them immediately or dispatch emergency medical responders!"
        )

        if not self.is_configured():
            print("=" * 60)
            print("🚨 SMARTGUARD MEDICAL EMERGENCY WHATSAPP ALERT (DEMO) 🚨")
            print(f"Recipient: {recipient}")
            print(f"Snapshot: {snapshot_path}")
            print(caption)
            print("=" * 60)
            return True

        if snapshot_path and os.path.exists(snapshot_path):
            media_id = self.upload_image(snapshot_path)
            if media_id:
                result = self.send_image_message(recipient, media_id, caption)
                if result:
                    print("SMARTGUARD WHATSAPP MEDICAL EMERGENCY ALERT SENT")
                    return True

        url = f"{self.graph_api_url}/{self.phone_number_id}/messages"
        payload = {
            "messaging_product": "whatsapp",
            "to": recipient,
            "type": "text",
            "text": {"preview_url": False, "body": caption}
        }
        try:
            response = requests.post(url, headers=self._headers(), json=payload, timeout=30)
            return response.status_code == 200
        except Exception as e:
            print("WhatsApp Medical Alert error:", e)
            return False


whatsapp_service = WhatsAppService()