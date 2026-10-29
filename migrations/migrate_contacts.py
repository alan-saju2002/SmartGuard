from app import create_app, db
from app.models import User

from sqlalchemy import inspect, text


app = create_app()


with app.app_context():

    print("=" * 60)
    print("SMARTGUARD DATABASE MIGRATION")
    print("=" * 60)

    inspector = inspect(db.engine)

    tables = inspector.get_table_names()

    print("Existing tables:")
    print(tables)

    # --------------------------------------------------------
    # CONTACTS TABLE
    # --------------------------------------------------------

    if "contacts" not in tables:

        print("Contacts table does not exist.")

        db.create_all()

        print("Contacts table created.")

    else:

        columns = inspector.get_columns("contacts")

        column_names = [
            column["name"]
            for column in columns
        ]

        print("Existing Contacts columns:")
        print(column_names)

        # ----------------------------------------------------
        # USER ID
        # ----------------------------------------------------

        if "user_id" not in column_names:

            print("Adding user_id column...")

            with db.engine.begin() as connection:

                connection.execute(
                    text(
                        """
                        ALTER TABLE contacts
                        ADD COLUMN user_id INTEGER
                        """
                    )
                )

            print("user_id column added.")

        else:

            print("user_id already exists.")

        # ----------------------------------------------------
        # NAME
        # ----------------------------------------------------

        if "name" not in column_names:

            print("Adding name column...")

            with db.engine.begin() as connection:

                connection.execute(
                    text(
                        """
                        ALTER TABLE contacts
                        ADD COLUMN name VARCHAR(100)
                        """
                    )
                )

            print("name column added.")

        # ----------------------------------------------------
        # PHONE
        # ----------------------------------------------------

        if "phone" not in column_names:

            print("Adding phone column...")

            with db.engine.begin() as connection:

                connection.execute(
                    text(
                        """
                        ALTER TABLE contacts
                        ADD COLUMN phone VARCHAR(30)
                        """
                    )
                )

            print("phone column added.")

        # ----------------------------------------------------
        # RELATIONSHIP
        # ----------------------------------------------------

        if "relationship" not in column_names:

            print("Adding relationship column...")

            with db.engine.begin() as connection:

                connection.execute(
                    text(
                        """
                        ALTER TABLE contacts
                        ADD COLUMN relationship VARCHAR(50)
                        """
                    )
                )

            print("relationship column added.")

        # ----------------------------------------------------
        # CALL ALERT
        # ----------------------------------------------------

        if "call_alert_enabled" not in column_names:

            print(
                "Adding call_alert_enabled column..."
            )

            with db.engine.begin() as connection:

                connection.execute(
                    text(
                        """
                        ALTER TABLE contacts
                        ADD COLUMN call_alert_enabled
                        BOOLEAN DEFAULT 1
                        """
                    )
                )

            print(
                "call_alert_enabled column added."
            )

        # ----------------------------------------------------
        # CREATED AT
        # ----------------------------------------------------

        if "created_at" not in column_names:

            print("Adding created_at column...")

            with db.engine.begin() as connection:

                connection.execute(
                    text(
                        """
                        ALTER TABLE contacts
                        ADD COLUMN created_at DATETIME
                        """
                    )
                )

            print("created_at column added.")

    # --------------------------------------------------------
    # FIND USER
    # --------------------------------------------------------

    first_user = User.query.order_by(
        User.id.asc()
    ).first()

    if first_user:

        print(
            "Using user ID:",
            first_user.id
        )

        # ----------------------------------------------------
        # ASSIGN OLD CONTACTS TO USER
        # ----------------------------------------------------

        with db.engine.begin() as connection:

            result = connection.execute(
                text(
                    """
                    UPDATE contacts
                    SET user_id = :user_id
                    WHERE user_id IS NULL
                    """
                ),
                {
                    "user_id": first_user.id
                }
            )

            print(
                "Existing contacts updated:",
                result.rowcount
            )

    else:

        print("No users found.")

    # --------------------------------------------------------
    # FIX NULL VALUES
    # --------------------------------------------------------

    with db.engine.begin() as connection:

        connection.execute(
            text(
                """
                UPDATE contacts
                SET call_alert_enabled = 1
                WHERE call_alert_enabled IS NULL
                """
            )
        )

        connection.execute(
            text(
                """
                UPDATE contacts
                SET created_at = CURRENT_TIMESTAMP
                WHERE created_at IS NULL
                """
            )
        )

    # --------------------------------------------------------
    # FINAL CHECK
    # --------------------------------------------------------

    inspector = inspect(db.engine)

    final_columns = inspector.get_columns(
        "contacts"
    )

    print()
    print("=" * 60)
    print("FINAL CONTACTS TABLE")
    print("=" * 60)

    for column in final_columns:

        print(
            column["name"],
            "->",
            column["type"]
        )

    print()
    print("=" * 60)
    print("DATABASE MIGRATION COMPLETED")
    print("=" * 60)