from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, abort
from models import db, Juego, Usuario
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import DataError
from flask_login import LoginManager, current_user, login_required
from werkzeug.exceptions import HTTPException, BadRequest, MethodNotAllowed
import logging
from flasgger import Swagger
from werkzeug.utils import secure_filename
import os

# Blueprints
from auth import auth_bp
from api.routes import api_bp

app = Flask(__name__, template_folder='templates', static_folder='static')
app.config['SECRET_KEY'] = 'cambiar_por_una_clave_segura_en_prod'
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:root@localhost/juegos'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max
app.config['UPLOAD_FOLDER'] = os.path.join('static', 'uploads')

# Crear carpeta uploads si no existe
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Init extensions
db.init_app(app)

# Logging to file
file_handler = logging.FileHandler('errors.log')
file_handler.setLevel(logging.ERROR)
app.logger.addHandler(file_handler)

# Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'
login_manager.session_protection = 'strong'


@login_manager.user_loader
def load_user(user_id):
    try:
        return Usuario.query.get(int(user_id))
    except Exception:
        return None

# Register blueprints
app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(api_bp)  # api_bp defines url_prefix '/api'


@app.context_processor
def inject_current_user():
    return {'current_user': current_user}

# Swagger
swagger = Swagger(app)

# -------------------------
# Rutas de la aplicación
# -------------------------
@app.route("/")
@app.route("/juegos")
@login_required
def juegos():
    juegos = Juego.query.order_by(Juego.id.desc()).all()
    return render_template("juegos.html", juegos=juegos)

@app.route("/agregar_juego")
@login_required
def formulario_agregar_juego():
    return render_template("agregar_juego.html")

@app.route("/guardar_juego", methods=["POST"])
@login_required
def guardar_juego():
    nombre = request.form.get("nombre", "").strip()
    descripcion = request.form.get("descripcion", "").strip()
    precio = request.form.get("precio", "0")
    imagen_archivo = request.files.get("imagen")
    
    imagen_nombre = 'default.jpg'
    
    if imagen_archivo and imagen_archivo.filename and allowed_file(imagen_archivo.filename):
        try:
            nombre_seguro = secure_filename(f"{nombre}_{os.urandom(8).hex()}.{imagen_archivo.filename.rsplit('.', 1)[1].lower()}")
            ruta_imagen = os.path.join(app.config['UPLOAD_FOLDER'], nombre_seguro)
            imagen_archivo.save(ruta_imagen)
            imagen_nombre = nombre_seguro
        except Exception as e:
            app.logger.error("Error guardar imagen: %s", e)
            flash("Error al guardar la imagen, se usará la predeterminada.")
    
    try:
        juego = Juego(nombre=nombre, descripcion=descripcion, precio=float(precio), imagen=imagen_nombre)
        db.session.add(juego)
        db.session.commit()
        flash("Juego agregado correctamente.")
    except Exception as e:
        db.session.rollback()
        app.logger.error("Error guardar_juego: %s", e)
        flash("Error al guardar el juego.")
    return redirect(url_for('juegos'))

@app.route("/formulario_editar_juego/<int:id>")
@login_required
def editar_juego(id):
    juego = Juego.query.get(id)
    if juego is None:
        flash("Juego no encontrado.")
        return redirect(url_for('juegos'))
    return render_template("editar_juego.html", juego=juego)

@app.route("/actualizar_juego", methods=["POST"])
@login_required
def actualizar_juego():
    try:
        id = int(request.form.get("id", 0))
        juego = Juego.query.get(id)
        if not juego:
            flash("Juego no encontrado.")
            return redirect(url_for('juegos'))
        
        juego.nombre = request.form.get("nombre", juego.nombre)
        juego.descripcion = request.form.get("descripcion", juego.descripcion)
        juego.precio = float(request.form.get("precio", juego.precio))
        
        # Manejo de imagen
        imagen_archivo = request.files.get("imagen")
        if imagen_archivo and imagen_archivo.filename and allowed_file(imagen_archivo.filename):
            try:
                # Eliminar imagen vieja si no es default
                if juego.imagen != 'default.jpg':
                    ruta_vieja = os.path.join(app.config['UPLOAD_FOLDER'], juego.imagen)
                    if os.path.exists(ruta_vieja):
                        os.remove(ruta_vieja)
                
                nombre_seguro = secure_filename(f"{juego.nombre}_{os.urandom(8).hex()}.{imagen_archivo.filename.rsplit('.', 1)[1].lower()}")
                ruta_imagen = os.path.join(app.config['UPLOAD_FOLDER'], nombre_seguro)
                imagen_archivo.save(ruta_imagen)
                juego.imagen = nombre_seguro
            except Exception as e:
                app.logger.error("Error actualizar imagen: %s", e)
                flash("Error al actualizar la imagen.")
        
        db.session.commit()
        flash("Juego actualizado correctamente.")
    except Exception as e:
        db.session.rollback()
        app.logger.error("Error actualizar_juego: %s", e)
        flash("Error al actualizar el juego.")
    return redirect(url_for('juegos'))

@app.route("/eliminar_juego", methods=["POST"])
@login_required
def eliminar_juego():
    try:
        id = int(request.form.get("id", 0))
        juego = Juego.query.get(id)
        if juego:
            # Eliminar imagen si no es default
            if juego.imagen != 'default.jpg':
                ruta_imagen = os.path.join(app.config['UPLOAD_FOLDER'], juego.imagen)
                if os.path.exists(ruta_imagen):
                    os.remove(ruta_imagen)
            
            db.session.delete(juego)
            db.session.commit()
            flash("Juego eliminado correctamente.")
        else:
            flash("Juego no encontrado.")
    except Exception as e:
        db.session.rollback()
        app.logger.error("Error eliminar_juego: %s", e)
        flash("Error al eliminar el juego.")
    return redirect(url_for('juegos'))

@app.route("/usuarios")
@login_required
def usuarios():
    if not current_user.is_authenticated or current_user.username != 'root':
        flash('Acceso denegado.')
        return redirect(url_for('juegos'))
    usuarios = Usuario.query.order_by(Usuario.id).all()
    return render_template("usuarios.html", usuarios=usuarios)

@app.route("/usuarios/delete", methods=["POST"])
@login_required
def eliminar_usuario():
    if not current_user.is_authenticated or current_user.username != 'root':
        flash('No autorizado.')
        return redirect(url_for('juegos'))
    try:
        id = int(request.form.get("id", 0))
        if id == current_user.id:
            flash('No puedes eliminarte a ti mismo.')
            return redirect(url_for('usuarios'))
        u = Usuario.query.get(id)
        if u:
            db.session.delete(u)
            db.session.commit()
            flash('Usuario eliminado.')
        else:
            flash('Usuario no encontrado.')
    except Exception as e:
        db.session.rollback()
        app.logger.error("Error eliminar_usuario: %s", e)
        flash('Error al eliminar usuario.')
    return redirect(url_for('usuarios'))

# -------------------------
# Rutas de prueba de errores
# -------------------------
@app.route("/prueba400")
def prueba400():
    abort(400)

@app.route("/prueba500")
def prueba500():
    1/0

# -------------------------
# Manejadores de error
# -------------------------
from flask import request as _flask_request

@app.errorhandler(BadRequest)
def handle_400(e):
    return render_template('400.html'), 400

@app.errorhandler(404)
def handle_404(e):
    return render_template('404.html'), 404

@app.errorhandler(MethodNotAllowed)
def handle_405(e):
    return render_template('405.html'), 405

@app.errorhandler(500)
def handle_500(e):
    return render_template('500.html'), 500

@app.errorhandler(HTTPException)
def handle_api_error(e):
    # Si la petición es a la API, devolver JSON
    if _flask_request.path.startswith('/api/'):
        response = e.get_response()
        response.data = jsonify(code=e.code, name=e.name, description=e.description).data
        response.content_type = 'application/json'
        return response
    return e

# -------------------------
# Arranque
# -------------------------
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(host="127.0.0.1", port=8000, debug=True)