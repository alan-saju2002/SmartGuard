from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    Response,
    stream_with_context,
    send_from_directory,
    jsonify
)

from flask_login import (
    login_user,
    logout_user,
    login_required,
    current_user
)

import os

from app import db, bcrypt

from app.models import User, Contact, Alert, Camera, CameraFeature

from app.camera import (
    generate_frames,
    start_camera,
    stop_camera
)

from app.services.call_service import call_service

from app.control_state import (
    set_home_mode,
    set_away_mode,
    set_camera_on,
    set_camera_off,
    set_alert_on,
    set_alert_off,
    set_recording_on,
    set_recording_off,
    is_camera_on,
    is_alert_on,
    is_recording_on,
    is_away_mode,
    is_home_mode
)


main = Blueprint(
    "main",
    __name__
)


# ============================================================
# DASHBOARD
# ============================================================

@main.route("/")
@login_required
def dashboard():

    try:

        total_alerts = Alert.query.count()

        new_alerts = Alert.query.filter_by(
            status="New"
        ).count()

        latest_alert = Alert.query.order_by(
            Alert.detected_at.desc()
        ).first()

    except Exception as e:

        print(
            "Dashboard database error:",
            e
        )

        total_alerts = 0
        new_alerts = 0
        latest_alert = None

    return render_template(
        "dashboard.html",
        total_alerts=total_alerts,
        new_alerts=new_alerts,
        latest_alert=latest_alert
    )


# ============================================================
# REGISTER
# ============================================================

@main.route(
    "/register",
    methods=["GET", "POST"]
)
def register():

    if request.method == "POST":

        name = request.form.get(
            "name",
            ""
        ).strip()

        email = request.form.get(
            "email",
            ""
        ).strip().lower()

        password = request.form.get(
            "password",
            ""
        )

        confirm_password = request.form.get(
            "confirm_password",
            ""
        )

        if not name or not email or not password:

            flash(
                "Please fill in all required fields.",
                "danger"
            )

            return redirect(
                url_for("main.register")
            )

        if password != confirm_password:

            flash(
                "Passwords do not match.",
                "danger"
            )

            return redirect(
                url_for("main.register")
            )

        existing_user = User.query.filter_by(
            email=email
        ).first()

        if existing_user:

            flash(
                "An account with this email already exists.",
                "warning"
            )

            return redirect(
                url_for("main.register")
            )

        hashed_password = bcrypt.generate_password_hash(
            password
        ).decode("utf-8")

        user = User(
            name=name,
            email=email,
            password=hashed_password
        )

        db.session.add(user)
        db.session.commit()

        flash(
            "Registration successful. Please login.",
            "success"
        )

        return redirect(
            url_for("main.login")
        )

    return render_template(
        "register.html"
    )


# ============================================================
# LOGIN
# ============================================================

@main.route(
    "/login",
    methods=["GET", "POST"]
)
def login():

    if current_user.is_authenticated:

        return redirect(
            url_for("main.dashboard")
        )

    if request.method == "POST":

        email = request.form.get(
            "email",
            ""
        ).strip().lower()

        password = request.form.get(
            "password",
            ""
        )

        user = User.query.filter_by(
            email=email
        ).first()

        if user and bcrypt.check_password_hash(
            user.password,
            password
        ):

            login_user(user)

            flash(
                "Login successful.",
                "success"
            )

            return redirect(
                url_for("main.dashboard")
            )

        flash(
            "Invalid email or password.",
            "danger"
        )

    return render_template(
        "login.html"
    )


# ============================================================
# LOGOUT
# ============================================================

@main.route("/logout")
@login_required
def logout():

    logout_user()

    flash(
        "You have been logged out.",
        "success"
    )

    return redirect(
        url_for("main.login")
    )


# ============================================================
# CAMERA PAGE (LIVE MONITORING - MULTI-CAMERA GRID)
# ============================================================

@main.route("/camera")
@login_required
def camera():

    try:
        user_cameras = Camera.query.filter_by(
            user_id=current_user.id,
            active=True
        ).order_by(
            Camera.created_at.asc()
        ).all()

        if not user_cameras:
            user_cameras = Camera.query.filter_by(
                user_id=current_user.id
            ).order_by(
                Camera.created_at.asc()
            ).all()
    except Exception as e:
        print("Error fetching cameras for live view:", e)
        user_cameras = []

    return render_template(
        "camera.html",
        cameras=user_cameras
    )


# ============================================================
# LIVE VIDEO STREAM (SUPPORT SINGLE & PER-CAMERA STREAMING)
# ============================================================

@main.route("/video")
@main.route("/video/<int:camera_id>")
@login_required
def video(camera_id=None):

    print("=" * 60)
    print(f"VIDEO STREAM REQUEST RECEIVED (camera_id={camera_id})")
    print("=" * 60)

    return Response(
        generate_frames(camera_id=camera_id),
        mimetype="multipart/x-mixed-replace; boundary=frame",
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma": "no-cache",
            "Expires": "0"
        }
    )


# ============================================================
# START CAMERA
# ============================================================

@main.route(
    "/camera/start",
    methods=["POST"]
)
@login_required
def camera_start():

    try:

        success = start_camera()

        if success:

            set_camera_on()

            flash(
                "Camera started successfully.",
                "success"
            )

        else:

            set_camera_off()

            flash(
                "Camera could not be started.",
                "danger"
            )

    except Exception as e:

        print(
            "Camera start error:",
            e
        )

        set_camera_off()

        flash(
            f"Camera error: {str(e)}",
            "danger"
        )

    return redirect(
        request.referrer
        or url_for("main.camera")
    )


# ============================================================
# STOP CAMERA
# ============================================================

@main.route(
    "/camera/stop",
    methods=["POST"]
)
@login_required
def camera_stop():

    try:

        stop_camera()

        set_camera_off()

        flash(
            "Camera stopped.",
            "success"
        )

    except Exception as e:

        print(
            "Camera stop error:",
            e
        )

        flash(
            f"Camera error: {str(e)}",
            "danger"
        )

    return redirect(
        request.referrer
        or url_for("main.camera")
    )


# ============================================================
# CAMERA MANAGEMENT
# ============================================================

@main.route("/cameras")
@login_required
def cameras():

    try:

        user_cameras = Camera.query.filter_by(
            user_id=current_user.id
        ).order_by(
            Camera.created_at.desc()
        ).all()

    except Exception as e:

        print("Cameras fetch error:", e)

        user_cameras = []

        flash(
            "Could not load cameras list.",
            "danger"
        )

    return render_template(
        "cameras.html",
        cameras=user_cameras
    )


# ============================================================
# ADD CAMERA
# ============================================================

@main.route(
    "/cameras/add",
    methods=["POST"]
)
@login_required
def add_camera():

    name = request.form.get("name", "").strip()

    location = request.form.get("location", "").strip()

    camera_type = request.form.get("camera_type", "webcam").strip()

    camera_url = request.form.get("camera_url", "0").strip()

    if not name:

        flash("Camera name is required.", "danger")

        return redirect(url_for("main.cameras"))

    try:

        new_camera = Camera(
            user_id=current_user.id,
            name=name,
            location=location,
            camera_type=camera_type,
            camera_url=camera_url,
            active=True,
            online=True
        )

        db.session.add(new_camera)

        db.session.flush()

        features = CameraFeature(
            camera_id=new_camera.id,
            person_detection=(request.form.get("person_detection") == "on"),
            fire_detection=(request.form.get("fire_detection") == "on"),
            movement_detection=(request.form.get("movement_detection") == "on"),
            elderly_care_detection=(request.form.get("elderly_care_detection") == "on"),
            motion_detection=(request.form.get("motion_detection") == "on"),
            recording_enabled=(request.form.get("recording_enabled") == "on"),
            alert_enabled=(request.form.get("alert_enabled") == "on"),
            whatsapp_alert_enabled=(request.form.get("whatsapp_alert_enabled") == "on"),
            call_alert_enabled=(request.form.get("call_alert_enabled") == "on")
        )

        db.session.add(features)

        db.session.commit()

        flash(f"Camera '{name}' added successfully!", "success")

    except Exception as e:

        db.session.rollback()

        print("Add camera error:", e)

        flash(f"Error adding camera: {str(e)}", "danger")

    return redirect(url_for("main.cameras"))


# ============================================================
# EDIT CAMERA
# ============================================================

@main.route(
    "/cameras/edit/<int:camera_id>",
    methods=["POST"]
)
@login_required
def edit_camera(camera_id):

    camera = Camera.query.filter_by(
        id=camera_id,
        user_id=current_user.id
    ).first_or_404()

    name = request.form.get("name", "").strip()

    location = request.form.get("location", "").strip()

    camera_type = request.form.get("camera_type", "webcam").strip()

    camera_url = request.form.get("camera_url", "0").strip()

    if name:

        camera.name = name

    camera.location = location

    camera.camera_type = camera_type

    camera.camera_url = camera_url

    if not camera.features:

        camera.features = CameraFeature(camera_id=camera.id)

    camera.features.person_detection = (request.form.get("person_detection") == "on")

    camera.features.fire_detection = (request.form.get("fire_detection") == "on")

    camera.features.movement_detection = (request.form.get("movement_detection") == "on")

    camera.features.elderly_care_detection = (request.form.get("elderly_care_detection") == "on")

    camera.features.motion_detection = (request.form.get("motion_detection") == "on")

    camera.features.recording_enabled = (request.form.get("recording_enabled") == "on")

    camera.features.alert_enabled = (request.form.get("alert_enabled") == "on")

    camera.features.whatsapp_alert_enabled = (request.form.get("whatsapp_alert_enabled") == "on")

    camera.features.call_alert_enabled = (request.form.get("call_alert_enabled") == "on")

    try:

        db.session.commit()

        flash(f"Camera '{camera.name}' updated successfully!", "success")

    except Exception as e:

        db.session.rollback()

        print("Edit camera error:", e)

        flash(f"Error updating camera: {str(e)}", "danger")

    return redirect(url_for("main.cameras"))


# ============================================================
# DELETE CAMERA
# ============================================================

@main.route(
    "/cameras/delete/<int:camera_id>",
    methods=["POST"]
)
@login_required
def delete_camera(camera_id):

    camera = Camera.query.filter_by(
        id=camera_id,
        user_id=current_user.id
    ).first_or_404()

    try:

        db.session.delete(camera)

        db.session.commit()

        flash("Camera deleted successfully.", "success")

    except Exception as e:

        db.session.rollback()

        print("Delete camera error:", e)

        flash(f"Error deleting camera: {str(e)}", "danger")

    return redirect(url_for("main.cameras"))






# ============================================================
# CONTROL CENTRE
# ============================================================

@main.route(
    "/control-center",
    methods=["GET", "POST"]
)
@login_required
def control_center():

    if request.method == "POST":

        action = request.form.get(
            "action",
            ""
        )

        print("=" * 60)
        print("CONTROL CENTRE ACTION")
        print("Action:", action)
        print("=" * 60)

        # ----------------------------------------------------
        # CAMERA ON
        # ----------------------------------------------------

        if action == "camera_on":

            try:

                success = start_camera()

                if success:

                    set_camera_on()

                    flash(
                        "Camera turned ON.",
                        "success"
                    )

                else:

                    set_camera_off()

                    flash(
                        "Camera could not be started.",
                        "danger"
                    )

            except Exception as e:

                print(
                    "Camera ON error:",
                    e
                )

                flash(
                    f"Camera error: {str(e)}",
                    "danger"
                )

        # ----------------------------------------------------
        # CAMERA OFF
        # ----------------------------------------------------

        elif action == "camera_off":

            try:

                stop_camera()

                set_camera_off()

                flash(
                    "Camera turned OFF.",
                    "success"
                )

            except Exception as e:

                print(
                    "Camera OFF error:",
                    e
                )

                flash(
                    f"Camera error: {str(e)}",
                    "danger"
                )

        # ----------------------------------------------------
        # ALERT ON
        # ----------------------------------------------------

        elif action == "alert_on":

            set_alert_on()

            flash(
                "Alert system activated.",
                "success"
            )

        # ----------------------------------------------------
        # ALERT OFF
        # ----------------------------------------------------

        elif action == "alert_off":

            set_alert_off()

            flash(
                "Alert system disabled.",
                "warning"
            )

        # ----------------------------------------------------
        # RECORDING ON
        # ----------------------------------------------------

        elif action == "recording_on":

            set_recording_on()

            flash(
                "Recording enabled.",
                "success"
            )

        # ----------------------------------------------------
        # RECORDING OFF
        # ----------------------------------------------------

        elif action == "recording_off":

            set_recording_off()

            flash(
                "Recording stopped.",
                "warning"
            )

        # ----------------------------------------------------
        # HOME MODE
        # ----------------------------------------------------

        elif action == "home_mode":

            try:

                set_home_mode()

                stop_camera()

                set_camera_off()
                set_alert_off()
                set_recording_off()

                flash(
                    "Security mode set to HOME. "
                    "Camera and alerts disabled.",
                    "info"
                )

            except Exception as e:

                print(
                    "HOME mode error:",
                    e
                )

                flash(
                    f"HOME mode error: {str(e)}",
                    "danger"
                )

        # ----------------------------------------------------
        # AWAY MODE
        # ----------------------------------------------------

        elif action == "away_mode":

            try:

                set_away_mode()

                success = start_camera()

                if success:

                    set_camera_on()
                    set_alert_on()

                    flash(
                        "AWAY mode activated. "
                        "Camera monitoring and alerts enabled.",
                        "success"
                    )

                else:

                    set_camera_off()

                    flash(
                        "AWAY mode activated, "
                        "but camera could not be started.",
                        "warning"
                    )

            except Exception as e:

                print(
                    "AWAY mode error:",
                    e
                )

                flash(
                    f"Unable to activate AWAY mode: {str(e)}",
                    "danger"
                )

    return render_template(
        "control_center.html"
    )


# ============================================================
# CONTACTS
# ============================================================

@main.route(
    "/contacts",
    methods=["GET", "POST"]
)
@login_required
def contacts():

    if request.method == "POST":

        name = request.form.get(
            "name",
            ""
        ).strip()

        phone = request.form.get(
            "phone",
            ""
        ).strip()

        email_input = request.form.get(
            "email",
            ""
        ).strip()

        relationship = request.form.get(
            "relationship",
            ""
        ).strip()

        call_alert_enabled = (
            request.form.get(
                "call_alert_enabled"
            )
            == "on"
        )

        if not name or not phone:

            flash(
                "Name and phone number are required.",
                "danger"
            )

            return redirect(
                url_for("main.contacts")
            )

        contact = Contact(
            user_id=current_user.id,
            name=name,
            email=email_input if email_input else current_user.email,
            phone=phone,
            active=True,
            relationship=relationship,
            call_alert_enabled=call_alert_enabled
        )

        try:

            db.session.add(contact)
            db.session.commit()

            flash(
                "Contact added successfully.",
                "success"
            )

        except Exception as e:

            db.session.rollback()

            print(
                "Contact database error:",
                e
            )

            flash(
                f"Could not add contact: {str(e)}",
                "danger"
            )

        return redirect(
            url_for("main.contacts")
        )

    contacts_list = Contact.query.filter_by(
        user_id=current_user.id
    ).order_by(
        Contact.created_at.desc()
    ).all()

    return render_template(
        "contacts.html",
        contacts=contacts_list
    )


# ============================================================
# DELETE CONTACT
# ============================================================

@main.route(
    "/contacts/delete/<int:contact_id>",
    methods=["POST"]
)
@login_required
def delete_contact(contact_id):

    contact = Contact.query.filter_by(
        id=contact_id,
        user_id=current_user.id
    ).first_or_404()

    db.session.delete(contact)
    db.session.commit()

    flash(
        "Contact deleted successfully.",
        "success"
    )

    return redirect(
        url_for("main.contacts")
    )


# ============================================================
# TOGGLE CALL ALERT
# ============================================================

@main.route(
    "/contacts/toggle/<int:contact_id>",
    methods=["POST"]
)
@login_required
def toggle_contact(contact_id):

    contact = Contact.query.filter_by(
        id=contact_id,
        user_id=current_user.id
    ).first_or_404()

    contact.call_alert_enabled = (
        not contact.call_alert_enabled
    )

    db.session.commit()

    if contact.call_alert_enabled:

        flash(
            f"Call alerts enabled for {contact.name}.",
            "success"
        )

    else:

        flash(
            f"Call alerts disabled for {contact.name}.",
            "warning"
        )

    return redirect(
        url_for("main.contacts")
    )


# ============================================================
# TEST CONTACT MESSAGE (WHATSAPP)
# ============================================================

@main.route("/contacts/test-message/<int:contact_id>", methods=["POST"])
@login_required
def test_contact_message(contact_id):

    contact = Contact.query.filter_by(
        id=contact_id,
        user_id=current_user.id
    ).first_or_404()

    if not contact.phone:
        flash("This contact does not have a valid phone number.", "danger")
        return redirect(url_for("main.contacts"))

    try:
        from app.services.whatsapp_service import whatsapp_service
        from markupsafe import Markup
        import urllib.parse

        clean_num = whatsapp_service.clean_phone_number(contact.phone)
        success = whatsapp_service.send_person_detection_alert(
            recipient=contact.phone,
            snapshot_path=None,
            confidence=0.95
        )

        caption = (
            "🚨 SMARTGUARD SECURITY ALERT 🚨\n\n"
            f"Trial alert message for {contact.name}!\n\n"
            "Detection Confidence: 95.0%\n"
            "Please check your premises immediately."
        )
        wa_url = f"https://wa.me/{clean_num}?text={urllib.parse.quote(caption)}"

        if success:
            msg = Markup(
                f"✅ Trial WhatsApp message sent to {contact.name} ({contact.phone})! "
                f"<a href='{wa_url}' target='_blank' style='color:#15803d; text-decoration:underline; font-weight:bold; margin-left:10px;'>💬 Also Open in Web WhatsApp</a>"
            )
            flash(msg, "success")
        else:
            msg = Markup(
                f"⚠️ WhatsApp Meta API auth warning. "
                f"<a href='{wa_url}' target='_blank' style='color:#2563eb; text-decoration:underline; font-weight:bold; margin-left:10px; font-size:15px;'>👉 CLICK HERE TO SEND TRIAL MESSAGE VIA WEB WHATSAPP ({clean_num})</a>"
            )
            flash(msg, "warning")

    except Exception as e:
        flash(f"Trial message error: {str(e)}", "danger")

    return redirect(url_for("main.contacts"))


# ============================================================
# TEST CONTACT EMAIL
# ============================================================

@main.route("/contacts/test-email-contact/<int:contact_id>", methods=["POST"])
@login_required
def test_contact_email(contact_id):

    contact = Contact.query.filter_by(
        id=contact_id,
        user_id=current_user.id
    ).first_or_404()

    try:
        from app.services.email_service import email_service
        target_email = contact.email or email_service.recipient_email or current_user.email

        if not target_email:
            flash("No recipient email configured for this contact or in Settings.", "warning")
            return redirect(url_for("main.contacts"))

        success = email_service.send_person_detection_alert(
            confidence=0.95,
            snapshot_path=None,
            alert_type="TRIAL ALERT",
            target_email=target_email
        )

        if success:
            flash(f"✅ Trial security alert email sent for {contact.name} ({target_email})!", "success")
        else:
            flash(f"⚠️ Email alert queued for {contact.name}. Verify Gmail SMTP credentials in Settings.", "warning")

    except Exception as e:
        flash(f"Trial email error: {str(e)}", "danger")

    return redirect(url_for("main.contacts"))


# ============================================================
# BROADCAST WHATSAPP ALERT TO ALL CONTACTS
# ============================================================

@main.route("/contacts/broadcast-whatsapp", methods=["POST"])
@login_required
def broadcast_whatsapp():
    try:
        from app.services.whatsapp_service import whatsapp_service
        from markupsafe import Markup
        import urllib.parse

        contacts = Contact.query.filter_by(user_id=current_user.id).all()
        if not contacts:
            flash("No registered family/emergency contacts found. Please add contacts below first.", "warning")
            return redirect(url_for("main.contacts"))

        success_count = 0
        failed_contacts = []

        for contact in contacts:
            if not contact.phone:
                continue
            clean_num = whatsapp_service.clean_phone_number(contact.phone)
            if not clean_num:
                continue

            # Try sending automated alert via Meta WhatsApp Cloud API
            ok = whatsapp_service.send_person_detection_alert(
                recipient=contact.phone,
                snapshot_path=None,
                confidence=0.98
            )

            caption = (
                "🚨 SMARTGUARD EMERGENCY SECURITY ALERT 🚨\n\n"
                f"Attention {contact.name}!\n"
                "Emergency broadcast alert triggered from SmartGuard Security System.\n\n"
                "Status: High Priority - Person / Motion Detected\n"
                "Please check premises or contact family immediately."
            )
            wa_url = f"https://wa.me/{clean_num}?text={urllib.parse.quote(caption)}"

            if ok:
                success_count += 1
            else:
                failed_contacts.append((contact.name, clean_num, wa_url))

        # Build informative feedback
        if success_count > 0 and not failed_contacts:
            flash(f"✅ Emergency WhatsApp broadcast delivered successfully to all {success_count} contact(s) via Meta API!", "success")
        elif success_count > 0 and failed_contacts:
            msg_parts = [f"✅ WhatsApp delivered to {success_count} contact(s) via Meta Cloud API.<br>"]
            msg_parts.append(f"⚠️ {len(failed_contacts)} number(s) not in Meta Cloud API allowed list (Meta Sandbox mode restriction):")
            for name, num, link in failed_contacts:
                msg_parts.append(f"<br>👉 <a href='{link}' target='_blank' style='color:#2563eb; font-weight:bold;'>Click here to send WhatsApp to {name} ({num}) directly</a>")
            flash(Markup("".join(msg_parts)), "warning")
        else:
            msg_parts = ["⚠️ Meta Cloud API error: Recipient numbers are not in your Meta Developer sandbox allowed list.<br>💡 <em>(In Meta Test Mode, add recipients under WhatsApp > API Setup > 'To' phone numbers list).</em><br><strong>Send to all your contacts directly via WhatsApp Web:</strong>"]
            for name, num, link in failed_contacts:
                msg_parts.append(f"<br>👉 <a href='{link}' target='_blank' style='color:#2563eb; font-weight:bold;'>Send WhatsApp to {name} ({num})</a>")
            flash(Markup("".join(msg_parts)), "warning")

    except Exception as e:
        flash(f"Broadcast WhatsApp error: {str(e)}", "danger")

    return redirect(url_for("main.contacts"))


# ============================================================
# BROADCAST EMAIL ALERT TO ALL CONTACTS
# ============================================================

@main.route("/contacts/broadcast-email", methods=["POST"])
@login_required
def broadcast_email():
    try:
        from app.services.email_service import email_service

        contacts = Contact.query.filter_by(user_id=current_user.id).all()
        if not contacts:
            flash("No registered contacts found.", "warning")
            return redirect(url_for("main.contacts"))

        sent_count = 0
        for contact in contacts:
            target_email = contact.email
            if target_email and "@" in target_email:
                ok = email_service.send_person_detection_alert(
                    confidence=0.98,
                    snapshot_path=None,
                    alert_type="EMERGENCY BROADCAST ALERT",
                    target_email=target_email
                )
                if ok:
                    sent_count += 1

        if sent_count > 0:
            flash(f"✅ Emergency alert emails sent to {sent_count} contact(s)!", "success")
        else:
            flash("⚠️ No contacts with email addresses found, or email service is not configured.", "warning")

    except Exception as e:
        flash(f"Broadcast email error: {str(e)}", "danger")

    return redirect(url_for("main.contacts"))


# ============================================================
# CAPTURED IMAGE
# ============================================================

@main.route(
    "/captured-image/<path:filename>"
)
@login_required
def captured_image(filename):

    project_root = os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            "..",
            ".."
        )
    )

    image_folder = os.path.join(
        project_root,
        "captured_images"
    )

    return send_from_directory(
        image_folder,
        filename
    )



# ============================================================
# HISTORY
# ============================================================

@main.route("/history")
@login_required
def history():

    try:

        alerts = Alert.query.order_by(
            Alert.detected_at.desc()
        ).all()

    except Exception as e:

        print(
            "History database error:",
            e
        )

        alerts = []

        flash(
            "Unable to load alert history.",
            "danger"
        )

    return render_template(
        "history.html",
        alerts=alerts
    )


# ============================================================
# REPORTS
# ============================================================

@main.route("/reports")
@login_required
def reports():

    try:

        alerts = Alert.query.order_by(
            Alert.detected_at.desc()
        ).all()

        total_alerts = len(alerts)

        new_alerts = sum(
            1
            for alert in alerts
            if alert.status == "New"
        )

        resolved_alerts = sum(
            1
            for alert in alerts
            if alert.status == "Resolved"
        )

    except Exception as e:

        print(
            "Reports database error:",
            e
        )

        alerts = []
        total_alerts = 0
        new_alerts = 0
        resolved_alerts = 0

        flash(
            "Unable to load reports.",
            "danger"
        )

    return render_template(
        "history.html",
        alerts=alerts,
        total_alerts=total_alerts,
        new_alerts=new_alerts,
        resolved_alerts=resolved_alerts,
        report_page=True
    )


# ============================================================
# FAMILY
# ============================================================

@main.route("/family")
@login_required
def family():

    try:

        family_contacts = (
            Contact.query
            .filter_by(
                user_id=current_user.id
            )
            .order_by(
                Contact.created_at.desc()
            )
            .all()
        )

    except Exception as e:

        print(
            "Family database error:",
            e
        )

        family_contacts = []

    return render_template(
        "family.html",
        contacts=family_contacts
    )


# ============================================================
# EMERGENCY CENTRE
# ============================================================

@main.route("/emergency-center", methods=["GET", "POST"])
@login_required
def emergency_center():

    from app.services.location_emergency_service import location_emergency_service
    from app.services.gemini_service import gemini_service

    if request.method == "POST":
        action_type = request.form.get("action_type", "")
        admin_loc_input = request.form.get("admin_location", "").strip()

        if action_type == "auto_location" or admin_loc_input:
            if admin_loc_input:
                success, msg = location_emergency_service.auto_update_stations(admin_loc_input, current_user)
                flash(msg, "success" if success else "warning")
            else:
                flash("Please enter a valid Admin / Security Location.", "warning")
            return redirect(url_for("main.emergency_center"))

        police_name = request.form.get("police_name", "").strip()
        police_phone = request.form.get("police_phone", "").strip()
        police_address = request.form.get("police_address", "").strip()

        fire_name = request.form.get("fire_name", "").strip()
        fire_phone = request.form.get("fire_phone", "").strip()
        fire_address = request.form.get("fire_address", "").strip()

        hospital_name = request.form.get("hospital_name", "").strip()
        hospital_phone = request.form.get("hospital_phone", "").strip()
        hospital_address = request.form.get("hospital_address", "").strip()

        if police_name: update_env_key("EMERGENCY_POLICE_NAME", police_name)
        if police_phone: update_env_key("EMERGENCY_POLICE_PHONE", police_phone)
        if police_address: update_env_key("EMERGENCY_POLICE_ADDRESS", police_address)

        if fire_name: update_env_key("EMERGENCY_FIRE_NAME", fire_name)
        if fire_phone: update_env_key("EMERGENCY_FIRE_PHONE", fire_phone)
        if fire_address: update_env_key("EMERGENCY_FIRE_ADDRESS", fire_address)

        if hospital_name: update_env_key("EMERGENCY_HOSPITAL_NAME", hospital_name)
        if hospital_phone: update_env_key("EMERGENCY_HOSPITAL_PHONE", hospital_phone)
        if hospital_address: update_env_key("EMERGENCY_HOSPITAL_ADDRESS", hospital_address)

        flash("Emergency First Responders & Station details updated successfully!", "success")
        return redirect(url_for("main.emergency_center"))

    try:
        emergency_contacts = (
            Contact.query
            .filter_by(
                user_id=current_user.id,
                active=True
            )
            .order_by(
                Contact.created_at.desc()
            )
            .all()
        )

        recent_alerts = (
            Alert.query
            .order_by(
                Alert.detected_at.desc()
            )
            .limit(5)
            .all()
        )

    except Exception as e:
        print("Emergency center error:", e)
        emergency_contacts = []
        recent_alerts = []

    user_loc = getattr(current_user, "admin_location", None) or os.getenv("ADMIN_LOCATION", "Central District, City Center")

    return render_template(
        "emergency_center.html",
        contacts=emergency_contacts,
        recent_alerts=recent_alerts,
        admin_location=user_loc,
        gemini_configured=gemini_service.is_configured(),
        police_name=os.getenv("EMERGENCY_POLICE_NAME", "Central Police Station & Control Room"),
        police_phone=os.getenv("EMERGENCY_POLICE_PHONE", "100"),
        police_address=os.getenv("EMERGENCY_POLICE_ADDRESS", "Main Road, Central District Police HQ"),
        fire_name=os.getenv("EMERGENCY_FIRE_NAME", "City Central Fire & Rescue Station"),
        fire_phone=os.getenv("EMERGENCY_FIRE_PHONE", "101"),
        fire_address=os.getenv("EMERGENCY_FIRE_ADDRESS", "Fire Command Division, Emergency Hub"),
        hospital_name=os.getenv("EMERGENCY_HOSPITAL_NAME", "City General Hospital & Emergency Trauma Unit"),
        hospital_phone=os.getenv("EMERGENCY_HOSPITAL_PHONE", "108"),
        hospital_address=os.getenv("EMERGENCY_HOSPITAL_ADDRESS", "Trauma Care Wing, General Hospital Campus")
    )


def update_env_key(key, value):
    env_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".env"))
    lines = []
    if os.path.exists(env_path):
        with open(env_path, "r") as f:
            lines = f.readlines()
    key_found = False
    new_lines = []
    for line in lines:
        if line.startswith(f"{key}="):
            new_lines.append(f"{key}={value}\n")
            key_found = True
        else:
            new_lines.append(line)
    if not key_found:
        new_lines.append(f"{key}={value}\n")
    with open(env_path, "w") as f:
        f.writelines(new_lines)
    os.environ[key] = value


# ============================================================
# SETTINGS
# ============================================================

@main.route("/settings", methods=["GET", "POST"])
@login_required
def settings():

    from app.services.location_emergency_service import location_emergency_service

    if request.method == "POST":
        form_type = request.form.get("form_type", "")

        if form_type == "whatsapp":
            token = request.form.get("meta_access_token", "").strip()
            phone_id = request.form.get("meta_phone_number_id", "").strip()

            if token:
                update_env_key("META_ACCESS_TOKEN", token)
            if phone_id:
                update_env_key("META_PHONE_NUMBER_ID", phone_id)

            from app.services.whatsapp_service import whatsapp_service
            whatsapp_service.access_token = token
            whatsapp_service.phone_number_id = phone_id

            flash("WhatsApp Cloud API credentials saved successfully!", "success")

        elif form_type == "email":
            mail_user = request.form.get("mail_username", "").strip()
            mail_pass = request.form.get("mail_password", "").strip()
            mail_recp = request.form.get("mail_recipient", "").strip()

            if mail_user:
                update_env_key("MAIL_USERNAME", mail_user)
            if mail_pass:
                update_env_key("MAIL_PASSWORD", mail_pass)
            if mail_recp:
                update_env_key("MAIL_RECIPIENT", mail_recp)

            from app.services.email_service import email_service
            email_service.sender_email = mail_user
            email_service.sender_password = mail_pass
            email_service.recipient_email = mail_recp

            flash("Email SMTP settings updated!", "success")

        elif form_type == "gemini":
            gemini_key = request.form.get("gemini_api_key", "").strip()
            if gemini_key:
                update_env_key("GEMINI_API_KEY", gemini_key)
                flash("✨ Google Gemini AI API Key saved successfully!", "success")
            else:
                update_env_key("GEMINI_API_KEY", "")
                flash("Gemini API Key cleared.", "info")

        elif form_type == "location":
            admin_loc = request.form.get("admin_location", "").strip()
            if admin_loc:
                success, msg = location_emergency_service.auto_update_stations(admin_loc, current_user)
                flash(msg, "success" if success else "warning")

        return redirect(url_for("main.settings"))

    user_loc = getattr(current_user, "admin_location", None) or os.getenv("ADMIN_LOCATION", "Central District, City Center")

    return render_template(
        "settings.html",
        meta_access_token=os.getenv("META_ACCESS_TOKEN", ""),
        meta_phone_number_id=os.getenv("META_PHONE_NUMBER_ID", ""),
        mail_username=os.getenv("MAIL_USERNAME", ""),
        mail_password=os.getenv("MAIL_PASSWORD", ""),
        mail_recipient=os.getenv("MAIL_RECIPIENT", ""),
        gemini_api_key=os.getenv("GEMINI_API_KEY", ""),
        admin_location=user_loc
    )


# ============================================================
# TEST WHATSAPP API DELIVERY
# ============================================================

@main.route("/settings/test-whatsapp")
@login_required
def test_whatsapp():

    try:
        from markupsafe import Markup
        from app.services.whatsapp_service import whatsapp_service
        contacts = Contact.query.filter_by(user_id=current_user.id).all()

        if not contacts:
            flash("No contacts found. Please add a contact number in Family & Contacts.", "warning")
            return redirect(url_for("main.settings"))

        target_contact = contacts[0]
        clean_num = whatsapp_service.clean_phone_number(target_contact.phone)

        success = whatsapp_service.send_person_detection_alert(
            recipient=target_contact.phone,
            snapshot_path=None,
            confidence=0.95
        )

        caption = (
            "🚨 SMARTGUARD SECURITY ALERT 🚨\n\n"
            "A person has been detected by your SmartGuard Security System!\n\n"
            "Detection Confidence: 95.0%\n"
            "Please check your premises immediately."
        )
        import urllib.parse
        wa_url = f"https://wa.me/{clean_num}?text={urllib.parse.quote(caption)}"

        if success:
            msg = Markup(
                f"✅ WhatsApp API message accepted by Meta! Sent to {target_contact.name} ({target_contact.phone}). "
                f"<a href='{wa_url}' target='_blank' style='color:#4ade80; text-decoration:underline; font-weight:bold; margin-left:10px;'>💬 Also Open in WhatsApp Web</a>"
            )
            flash(msg, "success")
        else:
            msg = Markup(
                f"⚠️ Meta API Token Auth Error (401 Expired or Invalid Token). "
                f"<a href='{wa_url}' target='_blank' style='color:#60a5fa; text-decoration:underline; font-weight:bold; margin-left:10px; font-size:16px;'>👉 CLICK HERE TO SEND ALERT VIA WHATSAPP WEB ({clean_num})</a>"
            )
            flash(msg, "warning")

    except Exception as e:
        flash(f"WhatsApp test error: {str(e)}", "danger")

    return redirect(url_for("main.settings"))


# ============================================================
# TEST EMAIL DELIVERY
# ============================================================

@main.route("/settings/test-email")
@login_required
def test_email():

    try:
        from app.services.email_service import email_service
        if not email_service.is_configured():
            flash("Email SMTP settings incomplete. Please configure Sender Email, Password & Recipient in Settings.", "warning")
            return redirect(url_for("main.settings"))

        success = email_service.send_test_email()
        if success:
            flash(f"✅ Test email successfully sent to {email_service.recipient_email}!", "success")
        else:
            flash("❌ Email delivery failed. Please verify your Gmail address and 16-character App Password.", "danger")
    except Exception as e:
        flash(f"Email test error: {str(e)}", "danger")

    return redirect(url_for("main.settings"))



# ============================================================
# SEND DIRECT WEB WHATSAPP LINK
# ============================================================

@main.route("/settings/send-direct-wa", methods=["POST"])
@login_required
def send_direct_wa():

    recipient = request.form.get("recipient", "").strip()
    from app.services.whatsapp_service import whatsapp_service
    clean_num = whatsapp_service.clean_phone_number(recipient)

    if not clean_num:
        flash("Invalid recipient phone number.", "danger")
        return redirect(url_for("main.settings"))

    caption = (
        "🚨 SMARTGUARD SECURITY ALERT 🚨\n\n"
        "A person has been detected by your SmartGuard Security System!\n\n"
        "Detection Confidence: 94.5%\n"
        "Time: Live Alert\n\n"
        "Please check your premises immediately."
    )

    import urllib.parse
    web_link = f"https://wa.me/{clean_num}?text={urllib.parse.quote(caption)}"

    return redirect(web_link)


# ============================================================
# INFORMATION
# ============================================================

@main.route("/information")
@login_required
def information():

    return render_template(
        "information.html"
    )


# ============================================================
# REPORT STATUS UPDATE
# ============================================================

@main.route(
    "/alert/resolve/<int:alert_id>",
    methods=["POST"]
)
@login_required
def resolve_alert(alert_id):

    alert = Alert.query.get_or_404(
        alert_id
    )

    alert.status = "Resolved"

    db.session.commit()

    flash(
        "Alert marked as resolved.",
        "success"
    )

    return redirect(
        request.referrer
        or url_for("main.history")
    )


# ============================================================
# AI SECURITY ASSISTANT PAGE & CHAT API
# ============================================================

@main.route("/assistant")
@login_required
def assistant():
    from app.services.gemini_service import gemini_service
    user_loc = getattr(current_user, "admin_location", None) or os.getenv("ADMIN_LOCATION", "Central District, City Center")
    return render_template("assistant.html", gemini_active=gemini_service.is_configured(), admin_location=user_loc)


@main.route("/api/chat", methods=["POST"])
@login_required
def api_chat():

    from flask import jsonify
    data = request.get_json() or {}
    raw_user_msg = data.get("message", "").strip()
    user_msg = raw_user_msg.lower()

    if not raw_user_msg:
        return jsonify({"response": "Please ask a question or select a prompt."}), 400

    cameras = Camera.query.filter_by(user_id=current_user.id).all()
    contacts = Contact.query.filter_by(user_id=current_user.id).all()
    alerts = Alert.query.order_by(Alert.detected_at.desc()).all()
    unresolved_alerts = [a for a in alerts if a.status == "New"]

    from app.control_state import is_away_mode, is_home_mode, is_camera_on, is_alert_on
    from app.services.whatsapp_service import whatsapp_service
    from app.services.email_service import email_service
    from app.services.gemini_service import gemini_service

    current_mode = "Away Mode (Full Protection)" if is_away_mode() else "Home Mode (Privacy Mode)"
    wa_status = "Configured & Active" if whatsapp_service.is_configured() else "Not Configured / Access Token Expired"
    email_status = "Configured & Active" if email_service.is_configured() else "Not Configured"
    admin_loc = getattr(current_user, "admin_location", None) or os.getenv("ADMIN_LOCATION", "Central District, City Center")

    context_info = {
        "admin_location": admin_loc,
        "system_mode": current_mode,
        "active_cameras_count": len(cameras),
        "camera_names": [c.name for c in cameras],
        "total_alerts": len(alerts),
        "unresolved_alerts": len(unresolved_alerts),
        "registered_contacts": len(contacts),
        "whatsapp_status": wa_status,
        "email_status": email_status,
        "police_station": os.getenv("EMERGENCY_POLICE_NAME", ""),
        "fire_station": os.getenv("EMERGENCY_FIRE_NAME", ""),
        "hospital_station": os.getenv("EMERGENCY_HOSPITAL_NAME", "")
    }

    # 1. Try Google Gemini API first if configured
    if gemini_service.is_configured():
        try:
            gemini_reply = gemini_service.ask_assistant(raw_user_msg, context_info)
            if gemini_reply:
                return jsonify({
                    "response": gemini_reply,
                    "gemini_active": True
                })
        except Exception as e:
            print("Gemini Assistant error:", e)

    # 2. Built-in Security Response Matrix fallback if Gemini Key is not set or offline
    if any(k in user_msg for k in ["status", "health", "system", "metrics", "mode"]):
        reply = (
            f"📊 **SmartGuard Live System Health & Status:**\n\n"
            f"• **Admin Location:** {admin_loc}\n"
            f"• **Current System Mode:** {current_mode}\n"
            f"• **Active Camera Streams:** {len(cameras)} registered camera(s)\n"
            f"• **Total Logged Alerts:** {len(alerts)} ({len(unresolved_alerts)} unresolved)\n"
            f"• **Registered Contacts:** {len(contacts)} contact(s)\n"
            f"• **WhatsApp API:** {wa_status}\n"
            f"• **Email SMTP:** {email_status}\n\n"
            f"Is there any specific system component or configuration you need help with?"
        )

    elif any(k in user_msg for k in ["whatsapp", "wa.me", "token", "meta", "phone number id"]):
        reply = (
            f"💬 **WhatsApp Notification Configuration Guide:**\n\n"
            f"1. Go to **Settings** (`/settings`) to input your **Meta Access Token** and **Phone Number ID**.\n"
            f"2. If Meta returns **Code 190 (Token Expired)**, generate a new temporary token from [developers.facebook.com](https://developers.facebook.com).\n"
            f"3. If Meta returns **Code 131030 (Recipient not allowed)**, add the recipient phone number to your Meta Developer Sandbox list.\n"
            f"4. **Instant Fallback:** You can click the **`💬 Send Alert via Web WhatsApp`** button in Settings or Contacts to send alerts via `https://wa.me/` link without API token limits!"
        )

    elif any(k in user_msg for k in ["email", "smtp", "gmail", "app password"]):
        reply = (
            f"📧 **Email Alert SMTP Configuration Guide:**\n\n"
            f"1. Go to **Settings** (`/settings`) -> **Email Alert SMTP Settings**.\n"
            f"2. Enter your **Sender Gmail Address**, **Gmail 16-character App Password**, and **Recipient Email**.\n"
            f"3. **How to get a Gmail App Password:** Enable 2-Step Verification on your Google Account, then go to [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords) to generate a 16-letter App Password.\n"
            f"4. Click **`📧 Test Email Delivery`** in Settings to test dispatch instantly!"
        )

    elif any(k in user_msg for k in ["person", "yolo", "intruder", "human"]):
        reply = (
            f"👤 **Person & Intruder Detection Engine (YOLOv8):**\n\n"
            f"• Powered by **Ultralytics YOLOv8** (`yolov8n.pt`).\n"
            f"• Identifies human presence in real-time camera streams.\n"
            f"• Draws a **Green Bounding Box** with live confidence score (`PERSON 95%`).\n"
            f"• Saves snapshot evidence to `captured_images/` and dispatches WhatsApp & Email alerts when confidence >= 50%."
        )

    elif any(k in user_msg for k in ["fire", "flame", "smoke"]):
        reply = (
            f"🔥 **Fire & Flame Detection Engine:**\n\n"
            f"• Uses **OpenCV HSV Color Spectrum Analysis** filtering hue `0-35`, saturation `120-255`, and value `180-255`.\n"
            f"• Applies 15 x 15 Gaussian Blur smoothing and contour area thresholding (> 1200 sq px).\n"
            f"• Draws a **Red Bounding Box** (`FIRE ALERT`) and immediately triggers emergency notifications."
        )

    elif any(k in user_msg for k in ["motion", "movement", "mobility", "care"]):
        reply = (
            f"👁️ **Motion & Mobility Tracking Engine:**\n\n"
            f"• Uses **OpenCV Temporal Frame Differencing** (Absolute Delta Frame Subtraction)\n"
            f"• Applies 21 x 21 Gaussian smoothing and binary thresholding.\n"
            f"• Detects physical movement and elderly mobility changes, rendering **Cyan Bounding Boxes** (`MOTION DETECTED`)."
        )

    elif any(k in user_msg for k in ["home", "away", "mode", "privacy"]):
        reply = (
            f"🛡️ **System Modes (Away vs Home Mode):**\n\n"
            f"• **Away Mode (Active Protection):** Full AI surveillance active. YOLO, Fire, and Motion algorithms capture evidence and send automated notifications.\n"
            f"• **Home Mode (Privacy Mode):** Camera streaming is paused to guarantee family privacy while keeping contact lists and emergency buttons ready."
        )

    elif any(k in user_msg for k in ["elderly", "parent", "fall", "collapse", "cardiac", "heart", "old", "spasm", "distress"]):
        reply = (
            f"👵 **Elderly Care & Sudden Collapse / Cardiac Event Monitoring:**\n\n"
            f"• **Sudden Posture & Fall Tracking:** Monitors person aspect ratio and vertical displacement. If an elderly person collapses or drops to the floor (`height/width < 0.72`), a high-priority alert is triggered.\n"
            f"• **Post-Collapse Immobility Timeout:** Detects if an individual remains motionless after a posture collapse.\n"
            f"• **High-Priority SOS Dispatches:** Instantly dispatches automated **WhatsApp Medical Photo Alerts**, **Email Evidence**, and **Phone Calls** to emergency contacts and nearest hospitals.\n"
            f"• **Enable per Camera:** Go to **Cameras** (`/cameras`) -> toggle **`👵 Elderly Care (Sudden Collapse & Fall)`**."
        )

    elif any(k in user_msg for k in ["add camera", "camera setup", "esp32", "rtsp", "ip camera"]):
        reply = (
            f"📷 **Camera Setup Guide:**\n\n"
            f"• **Webcam:** Set Camera Type to `webcam` and Camera Source to `0` (or `1` for secondary USB webcam).\n"
            f"• **IP Camera (RTSP):** Set Camera Type to `ip_camera` and Camera Source to your RTSP stream URL (`rtsp://username:password@ip_address:554/stream`).\n"
            f"• **ESP32-CAM (HTTP):** Set Camera Type to `esp32_cam` and Camera Source to `http://192.168.x.x:81/stream`."
        )

    else:
        reply = (
            f"🤖 **SmartGuard AI Security Assistant:**\n\n"
            f"I received your query: *'{data.get('message')}'*\n\n"
            f"Here are key topics I can help you with:\n"
            f"1. **Live System Health & Status** (ask 'status')\n"
            f"2. **WhatsApp & Email Alert Troubleshooting** (ask 'whatsapp' or 'email')\n"
            f"3. **AI Detection Engines (YOLO Person, Fire, Motion)** (ask 'detectors')\n"
            f"4. **Adding Cameras (Webcam, IP RTSP, ESP32-CAM)** (ask 'add camera')\n\n"
            f"Currently, your system is in **{current_mode}** at **{admin_loc}** with **{len(cameras)} active camera(s)** and **{len(alerts)} logged alert(s)**."
        )

    return jsonify({"response": reply, "gemini_active": False})


# ============================================================
# MOBILE APP & PWA API ENDPOINTS
# ============================================================

@main.route("/api/ping", methods=["GET"])
def api_ping():
    """Lightweight ping endpoint for Android App connectivity testing."""
    from app.control_state import is_away_mode
    return jsonify({
        "status": "online",
        "service": "SmartGuard",
        "version": "1.0.0",
        "mode": "Away" if is_away_mode() else "Home",
        "message": "SmartGuard Surveillance & AI Server is reachable."
    })


@main.route("/manifest.json")
def manifest():
    """Web App Manifest for Progressive Web App (PWA) installation."""
    static_folder = os.path.join(main.root_path, "..", "static")
    return send_from_directory(static_folder, "manifest.json", mimetype="application/manifest+json")


@main.route("/sw.js")
def service_worker():
    """Service Worker script for PWA caching and offline app shell."""
    static_folder = os.path.join(main.root_path, "..", "static")
    return send_from_directory(static_folder, "sw.js", mimetype="application/javascript")


@main.route("/download-apk")
def download_apk():
    """Directly download the SmartGuard Android APK."""
    apk_dir = os.path.join(main.root_path, "..", "static", "downloads")
    return send_from_directory(
        apk_dir,
        "SmartGuard.apk",
        as_attachment=True,
        download_name="SmartGuard.apk",
        mimetype="application/vnd.android.package-archive"
    )


@main.route("/download-ppt")
def download_ppt():
    """Directly download the SmartGuard PowerPoint presentation."""
    ppt_dir = os.path.join(main.root_path, "..", "static", "downloads")
    return send_from_directory(
        ppt_dir,
        "SmartGuard_Presentation.pptx",
        as_attachment=True,
        download_name="SmartGuard_Presentation.pptx",
        mimetype="application/vnd.openxmlformats-officedocument.presentationml.presentation"
    )


@main.route("/privacy-policy")
def privacy_policy():
    """Privacy policy required by Meta Developer App settings for Live mode."""
    return render_template("privacy_policy.html")


