from app import create_app
from app.models import User

app = create_app()

with app.app_context():

    users = User.query.all()

    print("Total Users:", len(users))

    if len(users) == 0:
        print("Database is empty!")

    for u in users:
        print(u.id, u.name, u.email)