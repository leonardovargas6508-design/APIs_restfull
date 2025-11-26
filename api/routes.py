from flask import Blueprint, jsonify, request, url_for
from models import db, Juego

api_bp = Blueprint('api', __name__, url_prefix='/api')

def juego_to_dict(juego):
    return {
        'id': juego.id,
        'nombre': juego.nombre,
        'descripcion': juego.descripcion,
        'precio': juego.precio
    }

@api_bp.route('/', methods=['GET'])
def index():
    """Listado de endpoints disponibles."""
    return jsonify({
        "endpoints": {
            "GET /api/juegos": "Listar juegos",
            "POST /api/juegos": "Crear juego",
            "GET /api/juegos/<id>": "Obtener juego por id",
            "PUT /api/juegos/<id>": "Actualizar juego",
            "DELETE /api/juegos/<id>": "Eliminar juego"
        }
    }), 200

@api_bp.route('/juegos', methods=['GET', 'POST'])
def juegos():
    """JuegoList: GET lista, POST crea."""
    if request.method == 'GET':
        juegos_list = Juego.query.order_by(Juego.id.desc()).all()
        return jsonify([juego_to_dict(j) for j in juegos_list]), 200

    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "JSON requerido"}), 400
    
    nombre = data.get('nombre')
    descripcion = data.get('descripcion')
    precio = data.get('precio')
    
    if not nombre or descripcion is None or precio is None:
        return jsonify({"error": "Campos requeridos: nombre, descripcion, precio"}), 400
    
    try:
        juego = Juego(nombre=str(nombre), descripcion=str(descripcion), precio=float(precio))
        db.session.add(juego)
        db.session.commit()
        return jsonify(juego_to_dict(juego)), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "No se pudo crear"}), 400

@api_bp.route('/juegos/<int:id>', methods=['GET', 'PUT', 'DELETE'])
def juego_resource(id):
    """JuegoResource: GET/PUT/DELETE."""
    juego = Juego.query.get(id)
    if not juego:
        return jsonify({"error": "No encontrado"}), 404

    if request.method == 'GET':
        return jsonify(juego_to_dict(juego)), 200

    if request.method == 'PUT':
        data = request.get_json(silent=True)
        if not data:
            return jsonify({"error": "JSON requerido"}), 400
        if 'nombre' in data:
            juego.nombre = data['nombre']
        if 'descripcion' in data:
            juego.descripcion = data['descripcion']
        if 'precio' in data:
            try:
                juego.precio = float(data['precio'])
            except Exception:
                return jsonify({"error": "Precio inválido"}), 400
        db.session.commit()
        return jsonify(juego_to_dict(juego)), 200

    if request.method == 'DELETE':
        db.session.delete(juego)
        db.session.commit()
        return '', 204

