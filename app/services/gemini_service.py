import os
import json
import urllib.request
import urllib.error
from dotenv import load_dotenv

load_dotenv()


class GeminiService:
    """
    Integration service for Google Gemini API.
    Provides natural language AI Assistance, security context analysis,
    and location-based emergency first responder lookups.
    """

    def __init__(self):
        self.default_model = "gemini-1.5-flash"

    @property
    def api_key(self):
        load_dotenv(override=True)
        return os.getenv("GEMINI_API_KEY", "").strip()

    def is_configured(self):
        return bool(self.api_key)

    def generate_content(self, prompt, system_instruction=None):
        """
        Call Gemini REST API with prompt and optional system instructions.
        Returns generated text response or None on failure.
        """
        if not self.is_configured():
            print("Gemini API Error: GEMINI_API_KEY is missing.")
            return None

        # Try gemini-1.5-flash first, fallback to gemini-2.0-flash or gemini-1.5-pro
        models_to_try = [
            "gemini-1.5-flash",
            "gemini-2.0-flash",
            "gemini-1.5-pro"
        ]

        for model_name in models_to_try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={self.api_key}"

            payload = {
                "contents": [
                    {
                        "parts": [
                            {"text": prompt}
                        ]
                    }
                ]
            }

            if system_instruction:
                payload["systemInstruction"] = {
                    "parts": [
                        {"text": system_instruction}
                    ]
                }

            try:
                json_data = json.dumps(payload).encode("utf-8")
                req = urllib.request.Request(
                    url,
                    data=json_data,
                    headers={"Content-Type": "application/json"},
                    method="POST"
                )

                with urllib.request.urlopen(req, timeout=12) as response:
                    res_body = response.read().decode("utf-8")
                    result = json.loads(res_body)

                    candidates = result.get("candidates", [])
                    if candidates:
                        parts = candidates[0].get("content", {}).get("parts", [])
                        if parts:
                            text_out = parts[0].get("text", "").strip()
                            if text_out:
                                return text_out
            except urllib.error.HTTPError as e:
                err_text = e.read().decode("utf-8", errors="ignore")
                print(f"Gemini API ({model_name}) HTTP Error {e.code}: {err_text}")
            except Exception as e:
                print(f"Gemini API call error ({model_name}):", str(e))

        return None

    def ask_assistant(self, user_msg, context_info=None):
        """
        Provide AI security assistant answers using Gemini API.
        Enriches response with SmartGuard live surveillance context.
        """
        if not self.is_configured():
            return None

        system_instruction = (
            "You are SmartGuard AI Security Assistant, an advanced AI security intelligence agent for a smart home & commercial surveillance system. "
            "Your role is to help administrators manage multi-camera feeds, YOLO person tracking, HSV fire & smoke detection, "
            "temporal motion differencing, emergency contacts, WhatsApp/Email alerts, and system security modes (Away vs Home Mode). "
            "Format your responses cleanly with GitHub-style markdown, bullet points, bold highlights, and clear actionable steps. "
            "Be professional, reassuring, precise, and concise."
        )

        full_prompt = f"System Context:\n{json.dumps(context_info or {}, indent=2)}\n\nUser Question:\n{user_msg}"
        return self.generate_content(full_prompt, system_instruction=system_instruction)

    def lookup_emergency_stations(self, location_name):
        """
        Use Gemini API to look up actual emergency responder contact information
        (Police Station, Fire Station, Hospital/Ambulance) for a given location.
        Returns a JSON object dict or None on failure.
        """
        if not self.is_configured() or not location_name:
            return None

        prompt = (
            f"Provide the specific local emergency contact details for the location: '{location_name}'.\n"
            f"Return ONLY a valid JSON object without markdown fences, formatted exactly as follows:\n"
            f"{{\n"
            f'  "police": {{"name": "...", "phone": "...", "address": "..."}},\n'
            f'  "fire": {{"name": "...", "phone": "...", "address": "..."}},\n'
            f'  "hospital": {{"name": "...", "phone": "...", "address": "..."}}\n'
            f"}}\n\n"
            f"Requirements:\n"
            f"- Use accurate real station names, landline/emergency phone numbers, and addresses for '{location_name}'.\n"
            f"- If exact landlines are unavailable, use national emergency helplines (e.g. 100/112 for Police, 101 for Fire, 108/102 for Hospital in India, or 911 in US) paired with the regional station names."
        )

        resp_text = self.generate_content(prompt)
        if not resp_text:
            return None

        try:
            # Strip potential ```json fences
            clean_text = resp_text.strip()
            if clean_text.startswith("```"):
                clean_text = clean_text.split("\n", 1)[-1]
            if clean_text.endswith("```"):
                clean_text = clean_text.rsplit("```", 1)[0]
            clean_text = clean_text.strip()
            if clean_text.startswith("json"):
                clean_text = clean_text[4:].strip()

            station_data = json.loads(clean_text)
            if "police" in station_data and "fire" in station_data and "hospital" in station_data:
                return station_data
        except Exception as e:
            print("Error parsing Gemini emergency lookup response:", e, "Raw output:", resp_text)

        return None


gemini_service = GeminiService()
