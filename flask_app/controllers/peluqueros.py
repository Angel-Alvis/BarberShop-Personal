from flask_app import app
from flask import render_template, request, redirect, flash, session
from flask_app.models.peluquero import Peluquero
import os
import json
from werkzeug.utils import secure_filename


def is_admin():
    return 'usuario_id' in session and session.get('rol') == 'admin'


ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}


def allowed_image(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_IMAGE_EXTENSIONS


@app.route('/admin/peluqueros')
def listar_peluqueros():
    if not is_admin():
        return redirect('/login')
    peluqueros = Peluquero.obtener_todos()
    return render_template('admin_peluqueros.html', peluqueros=peluqueros)


@app.route('/admin/peluqueros/nuevo')
def nuevo_peluquero():
    if not is_admin():
        return redirect('/login')
    return render_template('admin_peluquero_nuevo.html')


@app.route('/admin/peluquero/crear', methods=['POST'])
def crear_peluquero():
    if not is_admin():
        return redirect('/login')

    imagen = request.files.get('imagen')
    nombre_archivo = None

    carpeta = "flask_app/static/img/peluqueros"
    os.makedirs(carpeta, exist_ok=True)

    if imagen and imagen.filename != "" and allowed_image(imagen.filename):
        nombre_archivo = secure_filename(imagen.filename).lower()
        imagen.save(os.path.join(carpeta, nombre_archivo))

        imagen_json = json.dumps({
            "url": f"img/peluqueros/{nombre_archivo}"
        })
    else:
        imagen_json = None

    data = {
        "nombre": request.form['nombre'],
        "apellido": request.form['apellido'],
        "telefono": request.form['telefono'],
        "especialidad": request.form['especialidad'] or None,
        "imagen": imagen_json,
        "servicios_realizados": 0
    }

    Peluquero.insert(data)
    flash("Peluquero creado correctamente", "success")
    return redirect("/admin/peluqueros")


@app.route('/admin/peluqueros/editar/<int:id>')
def editar_peluquero(id):
    if not is_admin():
        return redirect('/login')
    peluquero = Peluquero.obtener_por_id({"id": id})
    return render_template("admin_peluquero_editar.html", peluquero=peluquero)


@app.route('/admin/peluqueros/actualizar/<int:id>', methods=['POST'])
def actualizar_peluquero(id):
    if not is_admin():
        return redirect('/login')

    peluquero_actual = Peluquero.obtener_por_id({"id": id})

    imagen = request.files.get("imagen")
    carpeta = "flask_app/static/img/peluqueros"

    if imagen and imagen.filename != "" and allowed_image(imagen.filename):
        nombre_archivo = secure_filename(imagen.filename).lower()
        imagen.save(os.path.join(carpeta, nombre_archivo))

        imagen_json = json.dumps({
            "url": f"img/peluqueros/{nombre_archivo}"
        })
    else:
        imagen_json = json.dumps(
            peluquero_actual.imagen) if peluquero_actual.imagen else None

    data = {
        "id": id,
        "nombre": request.form['nombre'],
        "apellido": request.form['apellido'],
        "telefono": request.form['telefono'],
        "especialidad": request.form['especialidad'],
        "imagen": imagen_json,
        "servicios_realizados": peluquero_actual.servicios_realizados,
        "disponible": request.form['disponible']
    }

    Peluquero.update(data)
    flash("Peluquero actualizado correctamente", "success")
    return redirect("/admin/peluqueros")


@app.route('/admin/peluqueros/eliminar/<int:id>', methods=['POST'])
def eliminar_peluquero(id):
    if not is_admin():
        return redirect('/login')
    Peluquero.delete({"id": id})
    flash("Peluquero eliminado correctamente", "success")
    return redirect("/admin/peluqueros")
