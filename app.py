from flask import Flask, render_template, request, redirect, flash,url_for,session
import pyodbc
from datetime import datetime

app = Flask(__name__)
app.secret_key = "secretkey123"

conn = pyodbc.connect(
    'DRIVER={ODBC Driver 17 for SQL Server};'
    'SERVER=DESKTOP-T6P7V89\\MSSQLSERVER01;'
    'DATABASE=la_bocha;'
    'UID=tetas;PWD=tetazas;TrustServerCertificate=yes'
)

cursor = conn.cursor()

@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        if 'register' in request.form:
            # Verificar si existe
            cursor.execute("SELECT * FROM Usuarios WHERE username=?", (username,))
            if cursor.fetchone():
                flash("El usuario ya existe.")
                
            else:
                cursor.execute("INSERT INTO Usuarios (username, password) VALUES (?, ?)", (username, password))
                conn.commit()
                flash("Usuario registrado correctamente.")

        elif 'login' in request.form:
            cursor.execute("SELECT * FROM Usuarios WHERE username=? AND password=?", (username, password))
            fila = cursor.fetchone()
            if fila:
                session['id_usuario'] = fila[0]   # 👈 guardás el ID del usuario
                session['username'] = fila[1]     # opcional: guardás el nombre también
                flash(f"¡Bienvenido, {username}!")
                return redirect(url_for('bienvenido'))
            else:
                flash("Usuario o contraseña incorrectos.")

        return redirect('/')

    return render_template('index.html')

@app.route('/bienvenido', methods=['GET'])
def welcom():
     return render_template('bienvenido.html')



@app.route('/pago', methods=['GET', 'POST'])
def pago():
    if request.method == 'POST':
        # Guardamos la hora seleccionada en sesión temporal
        session['horaSeleccionada'] = request.form['hora']
    hora = session.get('horaSeleccionada')
    return render_template('pago.html', hora=hora)


@app.route('/confirmar', methods=['POST'])
def confirmar():
   hora = session.get('horaSeleccionada')
   id_usuario = session.get('id_usuario')  # obtiene el id correcto de la sesión
   metodo_pago = request.form.get('pago')
   fecha_reserva = datetime.now()

   if hora and id_usuario:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM Horarios
            WHERE hora = ? AND CONVERT(date, fecha_reserva) = CONVERT(date, GETDATE())
        """, (hora,))
        existente = cursor.fetchone()

        if existente:
            flash("Esa hora ya fue reservada hoy. Elegí otra.")
            return "<h1 style='color:red; text-align:center;'>⚠️ Esa hora ya fue reservada hoy. Elegí otra.</h1>"
        else:
            cursor.execute("""
            INSERT INTO Horarios (id_usuario, hora, fecha_reserva)
            OUTPUT INSERTED.id
              VALUES (?, ?, ?)
        """,(id_usuario, hora, fecha_reserva))
            id_horario = cursor.fetchone()[0]


        # 3️⃣ Insertar en la tabla Pagos el método de pago
            cursor.execute("""
            INSERT INTO Pagos (id_horario, metodo_pago,hora)
            VALUES (?, ?,?)
        """, (id_horario, metodo_pago,hora))

        # 4️⃣ Confirmar los cambios
            conn.commit()
            flash("Reserva confirmada correctamente.")
            return "<h1 style='color:green; text-align:center;'>✅ Reserva confirmada correctamente.</h1>"
        
   else:
        return "Error: faltan datos para guardar la reserva", 400




@app.route('/bienvenido')
def bienvenido():
    return render_template('bienvenido.html')

@app.route('/pago')
def reserva():
    return render_template('pago.html')


if __name__ == '__main__':
    app.run(debug=True)
