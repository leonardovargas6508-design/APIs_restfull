# ...existing code...
from app import app
from models import db

with app.app_context():
    db.session.execute("ALTER TABLE usuarios MODIFY password VARCHAR(255) NOT NULL;")
    db.session.commit()
    print("ALTER TABLE ejecutado: password -> VARCHAR(255)")
# ...existing code...