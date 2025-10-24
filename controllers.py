# ...existing code...
from models import Juego, db

def insertar_juego(nombre, descripcion, precio):
    juego = Juego(nombre=nombre, descripcion=descripcion, precio=float(precio))
    db.session.add(juego)
    db.session.commit()

def obtener_juegos():
    return Juego.query.order_by(Juego.id.desc()).all()

def obtener_juego_por_id(id):
    return Juego.query.get(id)

def actualizar_juego(nombre, descripcion, precio, id):
    juego = Juego.query.get(id)
    if juego:
        juego.nombre = nombre
        juego.descripcion = descripcion
        juego.precio = float(precio)
        db.session.commit()
        return True
    return False

def eliminar_juego(id):
    juego = Juego.query.get(id)
    if juego:
        db.session.delete(juego)
        db.session.commit()
        return True
    return False
# ...existing code...