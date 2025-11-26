import sys
import os
from getpass import getpass

# ensure project root on path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app
from models import db, Usuario

def crear_usuario(username, password):
    with app.app_context():
        db.create_all()
        if Usuario.query.filter_by(username=username).first():
            print(f"Usuario '{username}' ya existe.")
            return
        u = Usuario(username=username)
        u.password = password
        db.session.add(u)
        db.session.commit()
        print(f"Usuario '{username}' creado exitosamente.")

if __name__ == "__main__":
    username = input("Usuario: ").strip()
    password = getpass("Contraseña: ")
    confirmar = getpass("Confirmar contraseña: ")
    if password != confirmar:
        print("Las contraseñas no coinciden.")
    else:
        crear_usuario(username, password)