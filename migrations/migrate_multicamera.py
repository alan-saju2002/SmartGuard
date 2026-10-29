from app import create_app, db

from app.models import (
    Camera,
    CameraFeature
)

from sqlalchemy import inspect, text


# ============================================================
# CREATE FLASK APP
# ============================================================

app = create_app()


# ============================================================
# DATABASE MIGRATION
# ============================================================

with app.app_context():

    print("=" * 70)
    print("SMARTGUARD MULTI-CAMERA DATABASE MIGRATION")
    print("=" * 70)

    inspector = inspect(db.engine)

    existing_tables = inspector.get_table_names()

    print()
    print("Existing database tables:")
    print(existing_tables)
    print()

    # --------------------------------------------------------
    # CREATE NEW TABLES
    # --------------------------------------------------------

    print("Creating new tables if they do not exist...")

    db.create_all()

    print("Camera tables checked.")
    print()

    # --------------------------------------------------------
    # CHECK ALERT TABLE
    # --------------------------------------------------------

    inspector = inspect(db.engine)

    alert_columns = [
        column["name"]
        for column in inspector.get_columns("alerts")
    ]

    print("Existing Alert columns:")
    print(alert_columns)
    print()

    # --------------------------------------------------------
    # ADD CAMERA_ID TO ALERTS
    # --------------------------------------------------------

    if "camera_id" not in alert_columns:

        print("Adding camera_id column to alerts...")

        try:

            with db.engine.begin() as connection:

                connection.execute(
                    text(
                        """
                        ALTER TABLE alerts
                        ADD COLUMN camera_id INTEGER
                        """
                    )
                )

            print(
                "camera_id added successfully."
            )

        except Exception as e:

            print(
                "Could not add camera_id:",
                e
            )

    else:

        print(
            "camera_id already exists."
        )

    # --------------------------------------------------------
    # ADD ALERT_TYPE TO ALERTS
    # --------------------------------------------------------

    if "alert_type" not in alert_columns:

        print("Adding alert_type column to alerts...")

        try:

            with db.engine.begin() as connection:

                connection.execute(
                    text(
                        """
                        ALTER TABLE alerts
                        ADD COLUMN alert_type VARCHAR(50)
                        """
                    )
                )

            print(
                "alert_type added successfully."
            )

        except Exception as e:

            print(
                "Could not add alert_type:",
                e
            )

    else:

        print(
            "alert_type already exists."
        )

    # --------------------------------------------------------
    # VERIFY TABLES
    # --------------------------------------------------------

    inspector = inspect(db.engine)

    final_tables = inspector.get_table_names()

    print()
    print("=" * 70)
    print("FINAL DATABASE TABLES")
    print("=" * 70)

    for table in final_tables:

        print(
            " -",
            table
        )

    print()

    # --------------------------------------------------------
    # CAMERA TABLE CHECK
    # --------------------------------------------------------

    if "cameras" in final_tables:

        print(
            "✓ cameras table ready."
        )

    else:

        print(
            "✗ cameras table missing."
        )

    # --------------------------------------------------------
    # CAMERA FEATURES TABLE CHECK
    # --------------------------------------------------------

    if "camera_features" in final_tables:

        print(
            "✓ camera_features table ready."
        )

    else:

        print(
            "✗ camera_features table missing."
        )

    print()
    print("=" * 70)
    print("MIGRATION COMPLETED")
    print("=" * 70)