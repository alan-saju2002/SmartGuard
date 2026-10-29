# run.py
import os
os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = "threads;1"
os.environ["OPENCV_VIDEOIO_PRIORITY_MSMF"] = "0"

import socket
from app import create_app


app = create_app()


def get_local_ips():
    """Detect local IP addresses for mobile access."""
    ips = set()
    try:
        hostname = socket.gethostname()
        for ip in socket.gethostbyname_ex(hostname)[2]:
            if not ip.startswith("127."):
                ips.add(ip)
    except Exception:
        pass

    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0.5)
        s.connect(("8.8.8.8", 80))
        routed_ip = s.getsockname()[0]
        s.close()
        ips.add(routed_ip)
    except Exception:
        pass

    return sorted(list(ips))


if __name__ == "__main__":
    local_ips = get_local_ips()
    primary_ip = local_ips[0] if local_ips else "127.0.0.1"

    print("=" * 64)
    print("        🛡️  SMARTGUARD AI SECURITY & MOBILE SERVER")
    print("=" * 64)
    print(f" * Local Desktop Web:    http://127.0.0.1:5000")
    print(f" * Mobile App (Wi-Fi):   http://{primary_ip}:5000")
    for ip in local_ips[1:]:
        print(f" * Alternative IP:       http://{ip}:5000")
    print(f" * Android Emulator:     http://10.0.2.2:5000")
    print("=" * 64)
    print(" Enter the 'Mobile App (Wi-Fi)' URL in your SmartGuard Android App.")
    print("=" * 64 + "\n")

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True,
        use_reloader=False,
        threaded=True
    )