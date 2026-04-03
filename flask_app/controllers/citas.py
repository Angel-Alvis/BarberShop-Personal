from datetime import datetime, timedelta, date
from flask_app import app
from flask import render_template, request, redirect, session, flash
from flask_app.models.cita import Cita
from flask_app.models.peluquero import Peluquero
from flask_app.models.horario_barbero import HorarioBarbero


def obtener_semana(fecha: date):
    hoy = date.today()
    inicio_semana = hoy - timedelta(days=hoy.weekday())  # Lunes
    return [inicio_semana + timedelta(days=i) for i in range(6)]  # Lunes-Sabado



@app.route('/citas/mis-citas')
def mis_citas_usuario():
    if "usuario_id" not in session:
        return redirect("/logout")

    data = {"usuario_id": session["usuario_id"]}

    proxima_cita = Cita.proxima(data)
    citas_pendientes = Cita.pendientes_usuario(data)

    return render_template(
        "mis_citas.html",
        proxima_cita=proxima_cita,
        citas_pendientes=citas_pendientes
    )


@app.route('/citas/agendar')
def agendar_cita():
    if "usuario_id" not in session:
        return redirect("/logout")

    peluqueros = Peluquero.obtener_todos()
    peluquero_id = request.args.get("peluquero_id", type=int)

    # Si no se ha elegido barbero todavía
    if not peluquero_id:
        return render_template("citas_semanal.html", peluqueros=peluqueros)

    peluquero = Peluquero.obtener_por_id({"id": peluquero_id})

    # GENERA FECHAS DE LA SEMANA

    dias_semana = obtener_semana(datetime.now().date())
    dias = ["lunes", "martes", "miercoles", "jueves", "viernes", "sabado"]

    semana = {}
    fechas = []

    ahora = datetime.now()

    for i, dia in enumerate(dias):
        fecha_real = dias_semana[i].strftime("%Y-%m-%d")
        fechas.append(fecha_real)

        # Horarios del barbero para ese día
        horarios = HorarioBarbero.get_by_barbero_and_dia({
            "barbero_id": peluquero_id,
            "dia": dia
        })

        # Agregamos la fecha a cada horario, marcando pasados como reservados
        lista_horarios = []
        for horario in horarios:
            es_pasado = False
            if dias_semana[i] < ahora.date():
                es_pasado = True
            elif dias_semana[i] == ahora.date():
                try:
                    hora_fin = datetime.strptime(horario.hora_fin, "%H:%M:%S").time()
                    if hora_fin <= ahora.time():
                        es_pasado = True
                except ValueError:
                    pass

            lista_horarios.append({
                "id": horario.id,
                "hora_inicio": horario.hora_inicio,
                "hora_fin": horario.hora_fin,
                "reservado": horario.reservado or es_pasado,
                "fecha": fecha_real
            })

        semana[dia] = lista_horarios

    return render_template(
        "citas_semanal.html",
        peluqueros=peluqueros,
        peluquero=peluquero,
        semana=semana,
        dias=dias,
        fechas=fechas,
        zip=zip
    )


@app.route('/citas/agendar/procesar', methods=['POST'])
def procesar_cita():
    if "usuario_id" not in session:
        return redirect("/logout")

    peluquero_id = request.form.get("peluquero_id")
    fecha = request.form.get("fecha")
    hora_inicio = request.form.get("hora_inicio")
    hora_fin = request.form.get("hora_fin")
    horario_id = request.form.get("horario_id")

    if not peluquero_id or not fecha or not hora_inicio or not horario_id:
        flash("Debe seleccionar fecha y hora", "error")
        return redirect(f"/citas/agendar?peluquero_id={peluquero_id}")

    data = {
        "usuario_id": session["usuario_id"],
        "peluquero_id": peluquero_id,
        "fecha": fecha,
        "hora": f'{hora_inicio} - {hora_fin}',
        "estado": "pendiente",
        "horario_id": horario_id,
        "notas": request.form.get("notas", ""),
    }

    Cita.crear(data)

    HorarioBarbero.reservar({"id": horario_id})

    flash("Cita creada correctamente", "success")
    return redirect("/citas/mis-citas")


@app.route('/citas/cancelar/<int:id>', methods=['POST'])
def cancelar_cita(id):
    if "usuario_id" not in session:
        return redirect("/logout")

    cita = Cita.obtener_por_id({"id": id})

    if not cita or cita.usuario_id != session["usuario_id"]:
        flash("No se puede cancelar esta cita", "error")
        return redirect("/citas/mis-citas")

    Cita.cancelar({
        "id": id,
        "motivo": "Cancelada por el usuario"
    })

    if cita.horario_id:
        HorarioBarbero.liberar({"id": cita.horario_id})

    flash("La cita ha sido cancelada", "success")
    return redirect("/citas/mis-citas")


@app.route('/citas')
def citas_redirect():
    return redirect('/citas/mis-citas')
