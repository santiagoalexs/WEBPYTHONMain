from flask import Flask, render_template, request, redirect, url_for, flash
from conexion import obtener_conexion

app = Flask(__name__)
app.secret_key = "💾_clave_secreta_segura_💻"

# 🏠 Página de inicio
@app.route('/')
def index():
    return render_template('index.html')

# ================== CIUDADES ==================
@app.route('/ciudades')
def ciudades():
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)
    cursor.execute("SELECT * FROM ciudad ORDER BY IdCiudad ASC")
    ciudades = cursor.fetchall()
    cursor.close()
    conexion.close()
    return render_template('ciudades.html', ciudades=ciudades)

@app.route('/agregar_ciudad', methods=['GET', 'POST'])
def agregar_ciudad():
    ciudad = None  # 👈 Para evitar errores de Jinja2
    if request.method == 'POST':
        nombre = request.form['nombreciudad']
        postal = request.form['codigopostal']
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute("INSERT INTO ciudad (nombreciudad, codigopostal) VALUES (%s, %s)", (nombre, postal))
        conexion.commit()
        cursor.close()
        conexion.close()
        flash("🏙️ Ciudad agregada exitosamente ✅")
        return redirect(url_for('ciudades'))
    return render_template('agregar_ciudad.html', ciudad=ciudad)

@app.route('/editar_ciudad/<int:id>', methods=['GET', 'POST'])
def editar_ciudad(id):
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)
    cursor.execute("SELECT * FROM ciudad WHERE IdCiudad = %s", (id,))
    ciudad = cursor.fetchone()

    if request.method == 'POST':
        nombre = request.form['nombreciudad']
        postal = request.form['codigopostal']
        cursor.execute("""
            UPDATE ciudad 
            SET nombreciudad = %s, codigopostal = %s 
            WHERE IdCiudad = %s
        """, (nombre, postal, id))
        conexion.commit()
        cursor.close()
        conexion.close()
        flash("✏️ Ciudad actualizada correctamente ✅")
        return redirect(url_for('ciudades'))

    cursor.close()
    conexion.close()
    return render_template('agregar_ciudad.html', ciudad=ciudad)

@app.route('/eliminar_ciudad/<int:id>')
def eliminar_ciudad(id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("DELETE FROM ciudad WHERE IdCiudad = %s", (id,))
    conexion.commit()
    cursor.close()
    conexion.close()
    flash("🗑️ Ciudad eliminada correctamente 💨")
    return redirect(url_for('ciudades'))



# ================== SEDES ==================
@app.route('/sedes')
def listado_sedes():
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)
    cursor.execute("""
        SELECT s.IdSede, s.nombresede, s.direccion, c.nombreciudad 
        FROM sede s
        LEFT JOIN ciudad c ON s.IdCiudad = c.IdCiudad
        ORDER BY s.IdSede ASC
    """)
    sedes = cursor.fetchall()
    cursor.close()
    conexion.close()
    return render_template('listasedes.html', sedes=sedes)

@app.route('/sede', methods=['GET', 'POST'])
@app.route('/sede/<int:id>', methods=['GET', 'POST'])
def sede(id=None):
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)
    cursor.execute("SELECT * FROM ciudad")
    ciudades = cursor.fetchall()

    sede = None
    if id:
        cursor.execute("SELECT * FROM sede WHERE IdSede = %s", (id,))
        sede = cursor.fetchone()

    if request.method == 'POST':
        nombre = request.form['nombresede']
        direccion = request.form['direccion']
        id_ciudad = request.form['IdCiudad']

        if id:  # Editar
            cursor.execute("""
                UPDATE sede SET nombresede=%s, direccion=%s, IdCiudad=%s WHERE IdSede=%s
            """, (nombre, direccion, id_ciudad, id))
            flash("✏️ Sede actualizada correctamente ✅")
        else:  # Agregar
            cursor.execute("""
                INSERT INTO sede (nombresede, direccion, IdCiudad) VALUES (%s, %s, %s)
            """, (nombre, direccion, id_ciudad))
            flash("🏫 Sede agregada exitosamente 🎉")

        conexion.commit()
        cursor.close()
        conexion.close()
        return redirect(url_for('listado_sedes'))

    cursor.close()
    conexion.close()
    return render_template('sedes.html', sede=sede, ciudades=ciudades)

@app.route('/eliminar_sede/<int:id>')
def eliminar_sede(id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("DELETE FROM sede WHERE IdSede = %s", (id,))
    conexion.commit()
    cursor.close()
    conexion.close()
    flash("🗑️ Sede eliminada correctamente 💨")
    return redirect(url_for('listado_sedes'))

# ================== PROFESORES ==================
@app.route('/profesores')
def profesores():
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)
    cursor.execute("""
        SELECT p.IdProfesor, p.nombre, p.apellido, p.especialidad, s.nombresede
        FROM profesor p
        LEFT JOIN sede s ON p.IdSede = s.IdSede
        ORDER BY p.IdProfesor ASC
    """)
    profesores = cursor.fetchall()
    cursor.close()
    conexion.close()
    return render_template('profesores.html', profesores=profesores)

@app.route('/agregar_profesor', methods=['GET', 'POST'])
def agregar_profesor():
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)
    cursor.execute("SELECT * FROM sede")
    sedes = cursor.fetchall()
    profesor = None

    if request.method == 'POST':
        data = (
            request.form['documento'],
            request.form['nombre'],
            request.form['apellido'],
            request.form['especialidad'],
            request.form['correo'],
            request.form['telefono'],
            request.form['IdSede']
        )
        cursor.execute("""
            INSERT INTO profesor (documento, nombre, apellido, especialidad, correo, telefono, IdSede)
            VALUES (%s,%s,%s,%s,%s,%s,%s)
        """, data)
        conexion.commit()
        flash("👨‍🏫 Profesor agregado exitosamente ✅")
        return redirect(url_for('profesores'))

    cursor.close()
    conexion.close()
    return render_template('agregar_profesor.html', profesor=profesor, sedes=sedes)

@app.route('/eliminar_profesor/<int:id>')
def eliminar_profesor(id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("DELETE FROM profesor WHERE IdProfesor = %s", (id,))
    conexion.commit()
    cursor.close()
    conexion.close()
    flash("🗑️ Profesor eliminado correctamente")
    return redirect(url_for('profesores'))

# ================== ESTUDIANTES ==================
@app.route('/estudiantes')
def estudiantes():
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)
    cursor.execute("""
        SELECT e.IdEstudiante, e.nombre, e.apellido, e.programa, e.semestre, s.nombresede
        FROM estudiante e
        LEFT JOIN sede s ON e.IdSede = s.IdSede
    """)
    estudiantes = cursor.fetchall()
    cursor.close()
    conexion.close()
    return render_template('estudiantes.html', estudiantes=estudiantes)

@app.route('/agregar_estudiante', methods=['GET', 'POST'])
def agregar_estudiante():
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)
    cursor.execute("SELECT * FROM sede")
    sedes = cursor.fetchall()
    estudiante = None

    if request.method == 'POST':
        data = (
            request.form['documento'],
            request.form['nombre'],
            request.form['apellido'],
            request.form['correo'],
            request.form['telefono'],
            request.form['programa'],
            request.form['semestre'],
            request.form['genero'],
            request.form['IdSede']
        )
        cursor.execute("""
            INSERT INTO estudiante (documento, nombre, apellido, correo, telefono, programa, semestre, genero, IdSede)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, data)
        conexion.commit()
        flash("🎓 Estudiante agregado correctamente ✅")
        return redirect(url_for('estudiantes'))

    cursor.close()
    conexion.close()
    return render_template('agregar_estudiante.html', estudiante=estudiante, sedes=sedes)

@app.route('/eliminar_estudiante/<int:id>')
def eliminar_estudiante(id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("DELETE FROM estudiante WHERE IdEstudiante = %s", (id,))
    conexion.commit()
    cursor.close()
    conexion.close()
    flash("🗑️ Estudiante eliminado correctamente 💨")
    return redirect(url_for('estudiantes'))

# ================== CURSOS ==================
@app.route('/cursos')
def cursos():
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)
    cursor.execute("""
        SELECT c.IdCurso, c.nombrecurso, c.creditos, p.nombre AS profesor
        FROM curso c
        LEFT JOIN profesor p ON c.IdProfesor = p.IdProfesor
    """)
    cursos = cursor.fetchall()
    cursor.close()
    conexion.close()
    return render_template('cursos.html', cursos=cursos)

@app.route('/agregar_curso', methods=['GET', 'POST'])
def agregar_curso():
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)
    cursor.execute("SELECT * FROM profesor")
    profesores = cursor.fetchall()
    curso = None

    if request.method == 'POST':
        cursor.execute("""
            INSERT INTO curso (nombrecurso, creditos, IdProfesor)
            VALUES (%s,%s,%s)
        """, (request.form['nombrecurso'], request.form['creditos'], request.form['IdProfesor']))
        conexion.commit()
        flash("📘 Curso agregado correctamente ✅")
        return redirect(url_for('cursos'))

    cursor.close()
    conexion.close()
    return render_template('agregar_curso.html', curso=curso, profesores=profesores)

@app.route('/eliminar_curso/<int:id>')
def eliminar_curso(id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("DELETE FROM curso WHERE IdCurso = %s", (id,))
    conexion.commit()
    cursor.close()
    conexion.close()
    flash("🗑️ Curso eliminado correctamente 💨")
    return redirect(url_for('cursos'))

# ================== MATRÍCULAS ==================
@app.route('/matriculas')
def matriculas():
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)
    cursor.execute("""
        SELECT m.IdMatricula, e.nombre AS estudiante, c.nombrecurso, m.fecha
        FROM matricula m
        LEFT JOIN estudiante e ON m.IdEstudiante = e.IdEstudiante
        LEFT JOIN curso c ON m.IdCurso = c.IdCurso
    """)
    matriculas = cursor.fetchall()
    cursor.close()
    conexion.close()
    return render_template('matriculas.html', matriculas=matriculas)

@app.route('/agregar_matricula', methods=['GET', 'POST'])
def agregar_matricula():
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)
    cursor.execute("SELECT * FROM estudiante")
    estudiantes = cursor.fetchall()
    cursor.execute("SELECT * FROM curso")
    cursos = cursor.fetchall()
    matricula = None

    if request.method == 'POST':
        cursor.execute("""
            INSERT INTO matricula (IdEstudiante, IdCurso)
            VALUES (%s,%s)
        """, (request.form['IdEstudiante'], request.form['IdCurso']))
        conexion.commit()
        flash("🧾 Matrícula agregada correctamente ✅")
        return redirect(url_for('matriculas'))

    cursor.close()
    conexion.close()
    return render_template('agregar_matricula.html', matricula=matricula, estudiantes=estudiantes, cursos=cursos)

@app.route('/eliminar_matricula/<int:id>')
def eliminar_matricula(id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("DELETE FROM matricula WHERE IdMatricula = %s", (id,))
    conexion.commit()
    cursor.close()
    conexion.close()
    flash("🗑️ Matrícula eliminada correctamente 💨")
    return redirect(url_for('matriculas'))

# ================== MISION Y VISION ==================
@app.route('/mision')
def mision():
    return render_template('mision.html')

@app.route('/vision')
def vision():
    return render_template('vision.html')

# ================== EJECUCIÓN ==================
if __name__ == '__main__':
    print("🌍 Servidor corriendo en http://127.0.0.1:5000 🚀")
    app.run(debug=True)
