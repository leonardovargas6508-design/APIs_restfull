from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash
from models import Usuario, db
from .forms import LoginForm, RegisterForm

auth_bp = Blueprint('auth', __name__, template_folder='../templates/auth')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('juegos'))
    form = LoginForm()
    if form.validate_on_submit():
        user = Usuario.query.filter_by(username=form.username.data.strip()).first()
        if user and user.verify_password(form.password.data):
            login_user(user, remember=form.remember.data)
            flash('Sesión iniciada.')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('juegos'))
        flash('Usuario o contraseña incorrectos.')
    return render_template('auth/login.html', form=form)

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Sesión cerrada.')
    return redirect(url_for('auth.login'))

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    # Cambia esta lógica si quieres solo root pueda crear usuarios
    form = RegisterForm()
    if form.validate_on_submit():
        username = form.username.data.strip()
        password = form.password.data
        if Usuario.query.filter_by(username=username).first():
            flash('El usuario ya existe.')
            return redirect(url_for('auth.register'))
        u = Usuario(username=username)
        u.password = password  # usa setter que hasheará
        db.session.add(u)
        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            flash('Error al crear usuario.')
            print('DEBUG register error:', e)
            return redirect(url_for('auth.register'))
        flash('Usuario creado. Inicia sesión.')
        return redirect(url_for('auth.login'))
    return render_template('auth/register.html', form=form)