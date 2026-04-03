from flask import render_template, session, redirect, request, flash
from flask_app import app
from flask_app.controllers.usuarios import is_admin
from flask_app.models.usuario import Usuario
from flask_app.models.peluquero import Peluquero
from flask_app.models.cita import Cita
from flask_bcrypt import Bcrypt
from flask import jsonify
bcrypt = Bcrypt(app)


# DASHBOARD ADMIN

@app.route('/dashboard/admin')
def dashboard_admin():

    if 'usuario_id' not in session:
        return redirect('/login')

    if session.get('rol') != 'admin':
        return redirect('/dashboard/usuario')

    data = {
        "total_usuarios": Usuario.total(),
        "total_peluqueros": Peluquero.total(),
        "peluqueros_activos": Peluquero.total_activos(),
        "total_citas_hoy": Cita.hoy(),
        "ultimas_citas": Cita.ultimas_admin(5)
    }

    usuario = Usuario.obtener_por_id({"id": session["usuario_id"]})

    return render_template("admin.html", nombre=usuario.nombre.capitalize(), **data)


# CRUD ADMIN USUARIOS

@app.route('/admin/usuarios')
def admin_usuarios():
    if not is_admin():
        return redirect('/login')

    usuarios = Usuario.obtener_todos()
    return render_template("admin_usuarios.html", usuarios=usuarios)


@app.route('/admin/usuarios/nuevo')
def admin_usuario_nuevo():
    if not is_admin():
        return redirect('/login')

    return render_template("admin_usuario_nuevo.html")


@app.route('/admin/usuarios/crear', methods=['POST'])
def admin_usuario_crear():
    if not is_admin():
        return redirect('/login')

    data = {
        "nombre": request.form['nombre'],
        "apellido": request.form['apellido'],
        "email": request.form['email'],
        "telefono": request.form.get('telefono'),
        "rol": request.form.get('rol', 'usuario'),
        "password": bcrypt.generate_password_hash(request.form['password'])
    }

    Usuario.crear(data)
    flash("Usuario creado correctamente", "success")
    return redirect('/admin/usuarios')


@app.route('/admin/usuarios/editar/<int:id>')
def admin_usuario_editar(id):
    if not is_admin():
        return redirect('/login')

    usuario = Usuario.obtener_por_id({"id": id})

    if not usuario:
        flash("Usuario no encontrado", "error")
        return redirect('/admin/usuarios')

    return render_template("admin_usuario_editar.html", usuario=usuario)


@app.route('/admin/usuarios/actualizar/<int:id>', methods=['POST'])
def admin_usuario_actualizar(id):
    if not is_admin():
        return redirect('/login')

    data = {
        "id": id,
        "nombre": request.form['nombre'],
        "apellido": request.form['apellido'],
        "email": request.form['email'],
        "telefono": request.form.get('telefono'),
        "rol": request.form.get('rol', 'usuario')
    }

    Usuario.actualizar(data)
    flash("Usuario actualizado correctamente", "success")
    return redirect('/admin/usuarios')


@app.route('/admin/usuarios/eliminar/<int:id>', methods=['POST'])
def admin_usuario_eliminar(id):
    if not is_admin():
        return redirect('/login')

    Usuario.eliminar({"id": id})
    flash("Usuario eliminado correctamente", "success")
    return redirect('/admin/usuarios')
