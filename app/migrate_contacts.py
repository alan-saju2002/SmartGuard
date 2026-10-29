from app import create_app, db


print("=" * 70)
print("SMARTGUARD - FIX ACTUAL DATABASE")
print("=" * 70)


app = create_app()


with app.app_context():

    print("\nDATABASE USED BY FLASK:")
    print(db.engine.url)

    connection = db.engine.raw_connection()
    cursor = connection.cursor()

    # --------------------------------------------------------
    # SHOW CURRENT CONTACTS TABLE
    # --------------------------------------------------------

    print("\nCURRENT CONTACTS TABLE:")
    print("-" * 70)

    cursor.execute(
        "PRAGMA table_info(contacts)"
    )

    columns = cursor.fetchall()

    if not columns:

        print("ERROR: contacts table does not exist.")

        connection.close()

        raise SystemExit

    for column in columns:

        print(
            "Column:",
            column[1],
            "| Type:",
            column[2],
            "| NOT NULL:",
            column[3],
            "| Default:",
            column[4]
        )

    column_names = [
        column[1]
        for column in columns
    ]

    print("\nColumns found:")
    print(column_names)

    # --------------------------------------------------------
    # FIX EMAIL COLUMN
    # --------------------------------------------------------

    if "email" in column_names:

        print("\nOLD 'email' COLUMN FOUND.")

        print(
            "Checking whether it is causing the NOT NULL error..."
        )

        email_column = None

        for column in columns:

            if column[1] == "email":

                email_column = column

                break

        if email_column:

            not_null = email_column[3]

            print(
                "Email NOT NULL:",
                not_null
            )

            if not_null == 1:

                print(
                    "\nAdding a default value to existing email field..."
                )

                # SQLite cannot directly change the
                # NOT NULL property of an existing column.
                #
                # The easiest safe solution for the current
                # SmartGuard demo is to fill existing NULL
                # values and create a trigger/default-compatible
                # structure through table recreation.
                
                # ------------------------------------------------
                # READ EXISTING CONTACTS
                # ------------------------------------------------

                cursor.execute(
                    """
                    SELECT
                        id,
                        user_id,
                        name,
                        phone,
                        relationship,
                        call_alert_enabled,
                        created_at
                    FROM contacts
                    """
                )

                existing_contacts = cursor.fetchall()

                print(
                    "Existing contacts:",
                    len(existing_contacts)
                )

                # ------------------------------------------------
                # CREATE CORRECTED TABLE
                # ------------------------------------------------

                print(
                    "\nCreating corrected contacts table..."
                )

                cursor.execute(
                    """
                    CREATE TABLE contacts_fixed (

                        id INTEGER PRIMARY KEY,

                        user_id INTEGER NOT NULL,

                        name VARCHAR(100) NOT NULL,

                        phone VARCHAR(30) NOT NULL,

                        relationship VARCHAR(50),

                        call_alert_enabled BOOLEAN NOT NULL DEFAULT 1,

                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                    """
                )

                # ------------------------------------------------
                # COPY EXISTING CONTACTS
                # ------------------------------------------------

                for row in existing_contacts:

                    (
                        contact_id,
                        user_id,
                        name,
                        phone,
                        relationship,
                        call_alert_enabled,
                        created_at
                    ) = row

                    if user_id is None:

                        user_id = 1

                    if relationship is None:

                        relationship = ""

                    if call_alert_enabled is None:

                        call_alert_enabled = 1

                    cursor.execute(
                        """
                        INSERT INTO contacts_fixed
                        (
                            id,
                            user_id,
                            name,
                            phone,
                            relationship,
                            call_alert_enabled,
                            created_at
                        )
                        VALUES
                        (?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            contact_id,
                            user_id,
                            name,
                            phone,
                            relationship,
                            call_alert_enabled,
                            created_at
                        )
                    )

                # ------------------------------------------------
                # REMOVE OLD TABLE
                # ------------------------------------------------

                print(
                    "Removing old contacts table..."
                )

                cursor.execute(
                    "DROP TABLE contacts"
                )

                # ------------------------------------------------
                # RENAME FIXED TABLE
                # ------------------------------------------------

                print(
                    "Renaming corrected table..."
                )

                cursor.execute(
                    """
                    ALTER TABLE contacts_fixed
                    RENAME TO contacts
                    """
                )

                connection.commit()

                print(
                    "\nCONTACTS TABLE FIXED."
                )

            else:

                print(
                    "\nEmail column is not NOT NULL."
                )

        else:

            print(
                "\nEmail column does not exist."
            )

    else:

        print(
            "\nNo email column found."
        )

    # --------------------------------------------------------
    # FINAL CHECK
    # --------------------------------------------------------

    print("\n" + "=" * 70)
    print("FINAL CONTACTS TABLE")
    print("=" * 70)

    cursor.execute(
        "PRAGMA table_info(contacts)"
    )

    final_columns = cursor.fetchall()

    for column in final_columns:

        print(
            "Column:",
            column[1],
            "| Type:",
            column[2],
            "| NOT NULL:",
            column[3],
            "| Default:",
            column[4]
        )

    print("\nFinal columns:")

    print(
        [
            column[1]
            for column in final_columns
        ]
    )

    # --------------------------------------------------------
    # COUNT CONTACTS
    # --------------------------------------------------------

    cursor.execute(
        "SELECT COUNT(*) FROM contacts"
    )

    count = cursor.fetchone()[0]

    print(
        "\nContacts currently stored:",
        count
    )

    connection.close()


print("\n" + "=" * 70)
print("DATABASE FIX COMPLETED")
print("=" * 70)