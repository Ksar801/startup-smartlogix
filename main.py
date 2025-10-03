# main.py
import os
from flask import Flask, request, jsonify
import psycopg2

app = Flask(__name__)

# Configuración conexión Cloud SQL
DB_USER = os.environ.get("DB_USER")
DB_PASS = os.environ.get("DB_PASS")
DB_NAME = os.environ.get("DB_NAME")
CLOUD_SQL_CONNECTION_NAME = os.environ.get("CLOUD_SQL_INSTANCE")

def get_conn():
    return psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASS,
        host=f"/cloudsql/{CLOUD_SQL_CONNECTION_NAME}"
    )

@app.route("/students", methods=["POST"])
def create_student():
    data = request.get_json()
    conn = get_conn(); cur = conn.cursor()
    cur.execute("INSERT INTO students (nombre, correo) VALUES (%s, %s) RETURNING id",
                (data["nombre"], data["correo"]))
    student_id = cur.fetchone()[0]
    conn.commit()
    cur.close(); conn.close()
    return jsonify({"id": student_id}), 201

@app.route("/courses", methods=["POST"])
def create_course():
    data = request.get_json()
    conn = get_conn(); cur = conn.cursor()
    cur.execute("INSERT INTO courses (titulo, descripcion) VALUES (%s, %s) RETURNING id",
                (data["titulo"], data.get("descripcion")))
    course_id = cur.fetchone()[0]
    conn.commit()
    cur.close(); conn.close()
    return jsonify({"id": course_id}), 201

@app.route("/enrollments", methods=["POST"])
def create_enrollment():
    data = request.get_json()
    conn = get_conn(); cur = conn.cursor()
    cur.execute("""INSERT INTO enrollments (student_id, course_id, estado, puntaje)
                   VALUES (%s, %s, 'Activo', 100) RETURNING id""",
                (data["student_id"], data["course_id"]))
    enrollment_id = cur.fetchone()[0]
    conn.commit()
    cur.close(); conn.close()
    return jsonify({"id": enrollment_id}), 201

@app.route("/enrollments/<int:eid>", methods=["PUT"])
def update_enrollment(eid):
    data = request.get_json()
    conn = get_conn(); cur = conn.cursor()
    cur.execute("UPDATE enrollments SET estado=%s WHERE id=%s RETURNING id",
                (data["estado"], eid))
    if cur.rowcount == 0:
        return jsonify({"error": "No encontrado"}), 404
    conn.commit()
    cur.close(); conn.close()
    return jsonify({"id": eid, "estado": data["estado"]})

@app.route("/students/<int:sid>/enrollments", methods=["GET"])
def list_enrollments(sid):
    conn = get_conn(); cur = conn.cursor()
    cur.execute("""SELECT e.id, c.titulo, e.estado, e.puntaje, e.fecha_matricula
                   FROM enrollments e JOIN courses c ON e.course_id=c.id
                   WHERE e.student_id=%s""", (sid,))
    rows = cur.fetchall()
    cur.close(); conn.close()
    result = [{"id": r[0], "curso": r[1], "estado": r[2], "puntaje": r[3], "fecha": str(r[4])} for r in rows]
    return jsonify(result)

@app.route("/students", methods=["GET"])
def list_students():
    conn = get_conn(); cur = conn.cursor()
    cur.execute("SELECT id, nombre, correo, fecha_registro FROM students")
    rows = cur.fetchall()
    cur.close(); conn.close()

    estudiantes = []
    for r in rows:
        estudiantes.append({
            "id": r[0],
            "nombre": r[1],
            "correo": r[2],
            "fecha_registro": str(r[3]) if r[3] else None
        })
    return jsonify(estudiantes)

@app.route("/courses", methods=["GET"])
def list_courses():
    conn = get_conn(); cur = conn.cursor()
    cur.execute("SELECT id, titulo, descripcion, fecha_creacion FROM courses")
    rows = cur.fetchall()
    cur.close(); conn.close()

    cursos = []
    for r in rows:
        cursos.append({
            "id": r[0],
            "titulo": r[1],
            "descripcion": r[2],
            "fecha_creacion": str(r[3]) if r[3] else None
        })
    return jsonify(cursos)

@app.route("/")
def index():
    return "API Academy corriendo 🚀"
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)

