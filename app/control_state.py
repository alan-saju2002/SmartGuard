security_mode = "AWAY"

camera_status = True
alert_status = True
recording_status = True


# ============================================================
# HOME MODE
# ============================================================

def set_home_mode():

    global security_mode
    global camera_status
    global alert_status
    global recording_status

    security_mode = "HOME"

    camera_status = False
    alert_status = False
    recording_status = False


# ============================================================
# AWAY MODE
# ============================================================

def set_away_mode():

    global security_mode
    global camera_status
    global alert_status

    security_mode = "AWAY"

    camera_status = True
    alert_status = True


# ============================================================
# CAMERA CONTROL
# ============================================================

def set_camera_on():

    global camera_status

    camera_status = True

    print("Camera status: ON")


def set_camera_off():

    global camera_status

    camera_status = False

    print("Camera status: OFF")


def is_camera_on():

    return camera_status


# ============================================================
# ALERT CONTROL
# ============================================================

def set_alert_on():

    global alert_status

    alert_status = True

    print("Alert status: ON")


def set_alert_off():

    global alert_status

    alert_status = False

    print("Alert status: OFF")


def is_alert_on():

    return alert_status


# ============================================================
# RECORDING CONTROL
# ============================================================

def set_recording_on():

    global recording_status

    recording_status = True


def set_recording_off():

    global recording_status

    recording_status = False


def is_recording_on():

    return recording_status


# ============================================================
# SECURITY MODE
# ============================================================

def is_home_mode():

    return security_mode == "HOME"


def is_away_mode():

    return security_mode == "AWAY"