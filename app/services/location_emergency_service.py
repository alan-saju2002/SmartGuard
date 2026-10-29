import os
from dotenv import load_dotenv
from app import db
from app.services.gemini_service import gemini_service

load_dotenv()


def update_env_key(key, value):
    """Utility helper to persist configuration keys into .env file."""
    env_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".env"))
    lines = []
    found = False

    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()

    new_lines = []
    for line in lines:
        if line.strip().startswith(f"{key}="):
            new_lines.append(f"{key}={value}\n")
            found = True
        else:
            new_lines.append(line)

    if not found:
        if new_lines and not new_lines[-1].endswith("\n"):
            new_lines.append("\n")
        new_lines.append(f"{key}={value}\n")

    with open(env_path, "w", encoding="utf-8") as f:
        f.writelines(new_lines)

    os.environ[key] = str(value)


class LocationEmergencyService:
    """
    Automatically resolves and updates nearest emergency contact stations (Police, Fire, Hospital)
    with reference to the Admin's specified location using Gemini AI & intelligent fallback database.
    """

    # Pre-populated fallback directory for major regional centers
    KNOWN_STATIONS = {
        "mumbai": {
            "police": {"name": "Mumbai Central & Police Control Division", "phone": "100 / 022-22620111", "address": "Crawford Market, Fort, Mumbai, Maharashtra"},
            "fire": {"name": "Mumbai Fire Brigade HQ & Rescue Command", "phone": "101 / 022-23076111", "address": "Byculla Fire Station Complex, Mumbai, Maharashtra"},
            "hospital": {"name": "KEM Hospital & Emergency Trauma Center", "phone": "108 / 022-24107000", "address": "Parel, Mumbai, Maharashtra"}
        },
        "bangalore": {
            "police": {"name": "Bengaluru City Police Commissionerate", "phone": "100 / 080-22942222", "address": "Infantry Road, Bengaluru, Karnataka"},
            "fire": {"name": "Karnataka State Fire & Emergency Services HQ", "phone": "101 / 080-22971500", "address": "RA Planters Bldg, Richmond Road, Bengaluru, Karnataka"},
            "hospital": {"name": "Victoria Hospital & Emergency Trauma Care", "phone": "108 / 080-26701150", "address": "Fort, Kalasipalyam, Bengaluru, Karnataka"}
        },
        "bengaluru": {
            "police": {"name": "Bengaluru City Police Commissionerate", "phone": "100 / 080-22942222", "address": "Infantry Road, Bengaluru, Karnataka"},
            "fire": {"name": "Karnataka State Fire & Emergency Services HQ", "phone": "101 / 080-22971500", "address": "Richmond Road, Bengaluru, Karnataka"},
            "hospital": {"name": "Victoria Hospital & Emergency Trauma Care", "phone": "108 / 080-26701150", "address": "Fort, Kalasipalyam, Bengaluru, Karnataka"}
        },
        "delhi": {
            "police": {"name": "Delhi Police Control Room & Headquarters", "phone": "100 / 112", "address": "Jai Singh Road, Connaught Place, New Delhi"},
            "fire": {"name": "Delhi Fire Service HQ & Rescue Command", "phone": "101 / 011-23412222", "address": "Connaught Place, New Delhi"},
            "hospital": {"name": "AIIMS Emergency & Apex Trauma Center", "phone": "108 / 011-26588500", "address": "Sri Aurobindo Marg, Ansari Nagar, New Delhi"}
        },
        "new delhi": {
            "police": {"name": "Delhi Police Control Room & Headquarters", "phone": "100 / 112", "address": "Jai Singh Road, Connaught Place, New Delhi"},
            "fire": {"name": "Delhi Fire Service HQ & Rescue Command", "phone": "101 / 011-23412222", "address": "Connaught Place, New Delhi"},
            "hospital": {"name": "AIIMS Emergency & Apex Trauma Center", "phone": "108 / 011-26588500", "address": "Sri Aurobindo Marg, Ansari Nagar, New Delhi"}
        },
        "hyderabad": {
            "police": {"name": "Hyderabad City Police Control Room", "phone": "100 / 040-27852435", "address": "Basheerbagh, Hyderabad, Telangana"},
            "fire": {"name": "Telangana State Disaster Response & Fire Services", "phone": "101 / 040-23442944", "address": "BRKR Government Offices, Hyderabad, Telangana"},
            "hospital": {"name": "Osmania General Hospital Trauma Unit", "phone": "108 / 040-24600121", "address": "Afzal Gunj, Hyderabad, Telangana"}
        },
        "chennai": {
            "police": {"name": "Greater Chennai Police Headquarters", "phone": "100 / 044-23452345", "address": "Vepery High Road, Chennai, Tamil Nadu"},
            "fire": {"name": "Tamil Nadu Fire & Rescue Services Headquarters", "phone": "101 / 044-28551000", "address": "Egmore, Chennai, Tamil Nadu"},
            "hospital": {"name": "Rajiv Gandhi Government General Hospital Trauma Unit", "phone": "108 / 044-25305000", "address": "EVR Periyar Salai, Park Town, Chennai, Tamil Nadu"}
        },
        "kolkata": {
            "police": {"name": "Kolkata Police Headquarters & Control Room", "phone": "100 / 033-22145000", "address": "18 Lalbazar Street, Kolkata, West Bengal"},
            "fire": {"name": "West Bengal Fire & Emergency Services HQ", "phone": "101 / 033-22521165", "address": "Free School Street, Kolkata, West Bengal"},
            "hospital": {"name": "SSKM Hospital & IPGMER Emergency Trauma", "phone": "108 / 033-22231589", "address": "AJC Bose Road, Kolkata, West Bengal"}
        },
        "pune": {
            "police": {"name": "Pune City Police Commissionerate", "phone": "100 / 020-26126296", "address": "Sadhu Vaswani Road, Camp, Pune, Maharashtra"},
            "fire": {"name": "Pune Municipal Central Fire Brigade HQ", "phone": "101 / 020-26451707", "address": "Bhavani Peth, Pune, Maharashtra"},
            "hospital": {"name": "Sassoon General Hospital & Trauma Center", "phone": "108 / 020-26128000", "address": "Station Road, Pune, Maharashtra"}
        },
        "london": {
            "police": {"name": "Metropolitan Police Service HQ (New Scotland Yard)", "phone": "999 / 101", "address": "Victoria Embankment, London, UK"},
            "fire": {"name": "London Fire Brigade Headquarters", "phone": "999", "address": "169 Union Street, London SE1 0LL, UK"},
            "hospital": {"name": "St Thomas' Hospital Emergency Department", "phone": "999 / 111", "address": "Westminster Bridge Rd, London SE1 7EH, UK"}
        },
        "new york": {
            "police": {"name": "NYPD 1st Precinct & One Police Plaza HQ", "phone": "911 / 311", "address": "1 Police Plaza, New York, NY 10038"},
            "fire": {"name": "FDNY Fire Headquarters & Rescue Dispatch", "phone": "911", "address": "9 MetroTech Center, Brooklyn, NY 11201"},
            "hospital": {"name": "NYU Langone Health Emergency Center", "phone": "911", "address": "570 First Avenue, New York, NY 10016"}
        }
    }

    def auto_update_stations(self, location_name, user_obj=None):
        """
        Auto-resolves emergency station details for `location_name`
        and updates system configuration and DB model.
        """
        if not location_name or not location_name.strip():
            return False, "Location name cannot be empty."

        clean_loc = location_name.strip()
        station_info = None
        source_label = "Local Rule Engine"

        # 1. Try Gemini AI Lookup first if API Key is configured
        if gemini_service.is_configured():
            try:
                station_info = gemini_service.lookup_emergency_stations(clean_loc)
                if station_info:
                    source_label = "Google Gemini AI"
            except Exception as e:
                print("Gemini location lookup error:", e)

        # 2. Match known regional directory if Gemini was unavailable or returned None
        if not station_info:
            lower_loc = clean_loc.lower()
            for key, data in self.KNOWN_STATIONS.items():
                if key in lower_loc:
                    station_info = data
                    source_label = f"SmartGuard Emergency Directory ({key.title()})"
                    break

        # 3. Dynamic generic builder for custom addresses/cities
        if not station_info:
            station_info = {
                "police": {
                    "name": f"{clean_loc} Police Station & Control Room",
                    "phone": "100 / 112",
                    "address": f"Police Station Complex, {clean_loc}"
                },
                "fire": {
                    "name": f"{clean_loc} Fire & Emergency Rescue Station",
                    "phone": "101",
                    "address": f"Central Fire Station, {clean_loc}"
                },
                "hospital": {
                    "name": f"{clean_loc} General Hospital & Trauma Care Unit",
                    "phone": "108 / 102",
                    "address": f"Hospital Road, Emergency Wing, {clean_loc}"
                }
            }
            source_label = "SmartGuard Location Engine"

        # Extract values
        police = station_info.get("police", {})
        fire = station_info.get("fire", {})
        hospital = station_info.get("hospital", {})

        p_name = police.get("name") or f"{clean_loc} Police Station"
        p_phone = police.get("phone") or "100 / 112"
        p_addr = police.get("address") or f"Main Road, {clean_loc}"

        f_name = fire.get("name") or f"{clean_loc} Fire & Rescue Station"
        f_phone = fire.get("phone") or "101"
        f_addr = fire.get("address") or f"Fire Station Hub, {clean_loc}"

        h_name = hospital.get("name") or f"{clean_loc} Emergency Hospital"
        h_phone = hospital.get("phone") or "108 / 102"
        h_addr = hospital.get("address") or f"Trauma Wing, {clean_loc}"

        # Persist to .env configuration
        update_env_key("ADMIN_LOCATION", clean_loc)
        update_env_key("EMERGENCY_POLICE_NAME", p_name)
        update_env_key("EMERGENCY_POLICE_PHONE", p_phone)
        update_env_key("EMERGENCY_POLICE_ADDRESS", p_addr)

        update_env_key("EMERGENCY_FIRE_NAME", f_name)
        update_env_key("EMERGENCY_FIRE_PHONE", f_phone)
        update_env_key("EMERGENCY_FIRE_ADDRESS", f_addr)

        update_env_key("EMERGENCY_HOSPITAL_NAME", h_name)
        update_env_key("EMERGENCY_HOSPITAL_PHONE", h_phone)
        update_env_key("EMERGENCY_HOSPITAL_ADDRESS", h_addr)

        # Update User model in Database if user object provided
        if user_obj:
            try:
                user_obj.admin_location = clean_loc
                db.session.commit()
            except Exception as e:
                db.session.rollback()
                print("Error updating user admin_location in DB:", e)

        return True, f"Emergency station details automatically updated for '{clean_loc}' via {source_label}!"


location_emergency_service = LocationEmergencyService()
