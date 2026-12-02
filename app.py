from datetime import datetime
from flask import Flask, flash, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.secret_key = 'clave-local-tickets'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tickets.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

PRIORIDADES = ('Baja', 'Media', 'Alta')
ESTADOS = ('Abierto', 'En Proceso', 'Resuelto')

class Ticket(db.Model):
    __tablename__ = 'tickets'

    id = db.Column(db.Integer, primary_key=True)
    usuario_solicitante = db.Column(db.String(100), nullable=False)
    descripcion_fallo = db.Column(db.Text, nullable=False)
    prioridad = db.Column(db.String(20), nullable=False, default='Media')
    estado = db.Column(db.String(20), nullable=False, default='Abierto')
    fecha_creacion = db.Column(db.DateTime, nullable=False, default=datetime.now)

with app.app_context():
    db.create_all()

@app.route('/', methods=['GET'])
def lista():
    solicitante = request.args.get('solicitante', '').strip()
    estado = request.args.get('estado', '').strip()

    query = Ticket.query
    if solicitante:
        query = query.filter(Ticket.usuario_solicitante.ilike(f'%{solicitante}%'))
    if estado in ESTADOS:
        query = query.filter(Ticket.estado == estado)

    tickets = query.order_by(Ticket.id.desc()).all()
    return render_template(
        'lista.html',
        tickets=tickets,
        solicitante=solicitante,
        estado=estado,
        prioridades=PRIORIDADES,
        estados=ESTADOS,
    )

@app.route('/nuevo', methods=['POST'])
def nuevo():
    solicitante = request.form.get('usuario_solicitante', '').strip()
    descripcion = request.form.get('descripcion_fallo', '').strip()
    prioridad = request.form.get('prioridad', 'Media')
    if prioridad not in PRIORIDADES:
        prioridad = 'Media'

    if not solicitante or not descripcion:
        flash('Completa el nombre del solicitante y la descripción.', 'error')
        return redirect(url_for('lista'))

    ticket = Ticket(
        usuario_solicitante=solicitante,
        descripcion_fallo=descripcion,
        prioridad=prioridad,
        estado='Abierto',
    )
    db.session.add(ticket)
    db.session.commit()
    flash(f'Ticket #{ticket.id} creado.', 'ok')
    return redirect(url_for('lista'))

@app.route('/ticket/<int:id>', methods=['GET', 'POST'])
def detalle(id):
    ticket = db.get_or_404(Ticket, id)

    if request.method == 'POST':
        solicitante = request.form.get('usuario_solicitante', '').strip()
        descripcion = request.form.get('descripcion_fallo', '').strip()
        prioridad = request.form.get('prioridad', ticket.prioridad)
        estado = request.form.get('estado', ticket.estado)

        if not solicitante or not descripcion:
            flash('Los campos de solicitante y descripción son obligatorios.', 'error')
            return redirect(url_for('detalle', id=id))

        ticket.usuario_solicitante = solicitante
        ticket.descripcion_fallo = descripcion
        if prioridad in PRIORIDADES:
            ticket.prioridad = prioridad
        if estado in ESTADOS:
            ticket.estado = estado

        db.session.commit()
        flash(f'Ticket #{ticket.id} actualizado.', 'ok')
        return redirect(url_for('lista'))

    return render_template(
        'detalle.html',
        ticket=ticket,
        prioridades=PRIORIDADES,
        estados=ESTADOS,
    )

@app.route('/ticket/<int:id>/estado', methods=['POST'])
def cambiar_estado(id):
    ticket = db.get_or_404(Ticket, id)
    nuevo_estado = request.form.get('estado', '')
    if nuevo_estado in ESTADOS:
        ticket.estado = nuevo_estado
        db.session.commit()
        flash(f'Ticket #{ticket.id} cambiado a {nuevo_estado}.', 'ok')
    return redirect(url_for('lista'))

@app.route('/ticket/<int:id>/eliminar', methods=['POST'])
def eliminar(id):
    ticket = db.get_or_404(Ticket, id)
    db.session.delete(ticket)
    db.session.commit()
    flash(f'Ticket #{id} eliminado.', 'ok')
    return redirect(url_for('lista'))

if __name__ == '__main__':
    app.run(debug=True)
