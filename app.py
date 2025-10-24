# ...existing code...
from flask import Flask, render_template, request, redirect, url_for, flash, session
from models import db, Juego, Usuario
import controllers as controlador_juegos
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import DataError

app = Flask(__name__, template_folder='templates', static_folder='static')
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:root@localhost/juegos'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = 'tu_clave_secreta'

db.init_app(app)

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'usuario_id' not in session:
            flash('Debes iniciar sesión primero.')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def current_user():
    if 'usuario_id' in session:
        return Usuario.query.get(session['usuario_id'])
    return None

@app.context_processor
def inject_current_user():
    return {'current_user': current_user()}

# Registro (permitir registro público)
@app.route("/register", methods=["GET", "POST"])
def register():
    puede_crear = (Usuario.query.count() == 0)
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        if not username or not password:
            flash("Usuario y contraseña obligatorios.")
            return redirect(url_for('register'))
        if password != confirm:
            flash("Las contraseñas no coinciden.")
            return redirect(url_for('register'))
        if Usuario.query.filter_by(username=username).first():
            flash("El usuario ya existe.")
            return redirect(url_for('register'))
        hashed = generate_password_hash(password)
        u = Usuario(username=username, password=hashed)
        db.session.add(u)
        try:
            db.session.commit()
        except DataError as e:
            db.session.rollback()
            flash("Error al guardar usuario: la columna password es demasiado corta. Ejecuta alter_password_column.py")
            print("DEBUG register DataError:", e)
            return redirect(url_for('register'))
        except Exception as e:
            db.session.rollback()
            flash("Error al crear usuario.")
            print("DEBUG register error:", e)
            return redirect(url_for('register'))
        flash("Usuario creado correctamente.")
        return redirect(url_for('login'))
    return render_template("register.html", puede_crear=puede_crear)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        usuario = Usuario.query.filter_by(username=username).first()
        print("DEBUG login - usuario encontrado:", bool(usuario))
        if usuario:
            print("DEBUG login - len(stored_hash) =", len(usuario.password))
        if usuario and check_password_hash(usuario.password, password):
            session['usuario_id'] = usuario.id
            flash("Sesión iniciada correctamente.")
            return redirect(url_for('juegos'))
        flash("Usuario o contraseña incorrectos.")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop('usuario_id', None)
    flash("Sesión cerrada.")
    return redirect(url_for('login'))

@app.route("/")
@app.route("/juegos")
@login_required
def juegos():
    juegos = controlador_juegos.obtener_juegos()
    return render_template("juegos.html", juegos=juegos)

@app.route("/agregar_juego")
@login_required
def formulario_agregar_juego():
    return render_template("agregar_juego.html")

@app.route("/guardar_juego", methods=["POST"])
@login_required
def guardar_juego():
    nombre = request.form.get("nombre", "")
    descripcion = request.form.get("descripcion", "")
    precio = request.form.get("precio", "0")
    controlador_juegos.insertar_juego(nombre, descripcion, precio)
    flash("Juego agregado correctamente.")
    return redirect(url_for('juegos'))

@app.route("/formulario_editar_juego/<int:id>")
@login_required
def editar_juego(id):
    juego = controlador_juegos.obtener_juego_por_id(id)
    if juego is None:
        flash("Juego no encontrado.")
        return redirect(url_for('juegos'))
    return render_template("editar_juego.html", juego=juego)

@app.route("/actualizar_juego", methods=["POST"])
@login_required
def actualizar_juego():
    id = int(request.form.get("id", 0))
    nombre = request.form.get("nombre", "")
    descripcion = request.form.get("descripcion", "")
    precio = request.form.get("precio", "0")
    if controlador_juegos.actualizar_juego(nombre, descripcion, precio, id):
        flash("Juego actualizado correctamente.")
    else:
        flash("Error al actualizar el juego.")
    return redirect(url_for('juegos'))

@app.route("/eliminar_juego", methods=["POST"])
@login_required
def eliminar_juego():
    id = int(request.form.get("id", 0))
    if controlador_juegos.eliminar_juego(id):
        flash("Juego eliminado correctamente.")
    else:
        flash("Error al eliminar el juego.")
    return redirect(url_for('juegos'))

@app.route("/usuarios")
@login_required
def usuarios():
    user = current_user()
    if not user or user.username != 'root':
        flash('Acceso denegado.')
        return redirect(url_for('juegos'))
    usuarios = Usuario.query.order_by(Usuario.id).all()
    return render_template("usuarios.html", usuarios=usuarios)

@app.route("/usuarios/delete", methods=["POST"])
@login_required
def eliminar_usuario():
    user = current_user()
    if not user or user.username != 'root':
        flash('No autorizado.')
        return redirect(url_for('juegos'))
    id = int(request.form.get("id", 0))
    if id == user.id:
        flash('No puedes eliminarte a ti mismo.')
        return redirect(url_for('usuarios'))
    u = Usuario.query.get(id)
    if u:
        db.session.delete(u)
        db.session.commit()
        flash('Usuario eliminado.')
    else:
        flash('Usuario no encontrado.')
    return redirect(url_for('usuarios'))

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(host="127.0.0.1", port=8000, debug=True)
# ...existing code...