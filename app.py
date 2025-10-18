# ...existing code...
from flask import Flask, render_template, request, redirect, url_for, flash, session
from models import db, Juego, Usuario
import controlador_juegos
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash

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

@app.route("/register", methods=["GET", "POST"])
def register():
    # permitir primer registro si no hay usuarios; después solo root puede crear
    puede_crear = (Usuario.query.count() == 0)
    user = current_user()
    if request.method == "POST":
        # backend valida permisos: si no puede crear, redirige
        if not puede_crear and (not user or user.username != 'root'):
            flash('Solo el administrador puede crear nuevos usuarios.')
            return redirect(url_for('login'))
        username = request.form["username"].strip()
        password = request.form["password"]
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
        u = Usuario(username=username, password=generate_password_hash(password))
        db.session.add(u)
        db.session.commit()
        flash("Usuario creado correctamente.")
        return redirect(url_for('login'))
    return render_template("register.html", puede_crear=puede_crear)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]
        usuario = Usuario.query.filter_by(username=username).first()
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
    nombre = request.form["nombre"]
    descripcion = request.form["descripcion"]
    precio = request.form["precio"]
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
    id = int(request.form["id"])
    nombre = request.form["nombre"]
    descripcion = request.form["descripcion"]
    precio = request.form["precio"]
    if controlador_juegos.actualizar_juego(nombre, descripcion, precio, id):
        flash("Juego actualizado correctamente.")
    else:
        flash("Error al actualizar el juego.")
    return redirect(url_for('juegos'))

@app.route("/eliminar_juego", methods=["POST"])
@login_required
def eliminar_juego():
    id = int(request.form["id"])
    if controlador_juegos.eliminar_juego(id):
        flash("Juego eliminado correctamente.")
    else:
        flash("Error al eliminar el juego.")
    return redirect(url_for('juegos'))

# gestión de usuarios (solo root)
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