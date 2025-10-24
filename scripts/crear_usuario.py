# ...existing code...
from getpass import getpass
from werkzeug.security import generate_password_hash
from app import app
from models import db, Usuario

def crear_usuario(username, password):
    with app.app_context():
        db.create_all()
        if Usuario.query.filter_by(username=username).first():
            print("Usuario ya existe.")
            return
        u = Usuario(username=username, password=generate_password_hash(password))
        db.session.add(u)
        db.session.commit()
        print(f"Usuario '{username}' creado (id={u.id}).")

if __name__ == "__main__":
    username = input("Usuario: ").strip()
    password = getpass("Contraseña: ")
    confirmar = getpass("Confirmar contraseña: ")
    if password != confirmar:
        print("Las contraseñas no coinciden.")
    else:
        crear_usuario(username, password)
# ...existing code...