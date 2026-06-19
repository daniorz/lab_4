from flask import Flask, render_template, request, redirect, session
from db import get_connection
app = Flask(__name__)
app.secret_key = "123"

# =========================
# COMENTARIOS (HTML)
# =========================
comentarios = []

@app.route("/")
def inicio():
    return render_template("comentarios.html", comentarios=comentarios)

@app.route("/comentario", methods=["POST"])
def comentario():
    mensaje = request.form["mensaje"]
    comentarios.append(mensaje)
    if len(mensaje) > 200:
        return "Comentario demasiado largo"
    
    return render_template("comentarios.html", comentarios=comentarios)

if __name__ == "__main__":
    app.run(debug=True)


# =========================
# LOGIN (SQL INJECTION)
# =========================
@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        user = request.form["usuario"]
        pwd = request.form["password"]

        conn = get_connection()
        cursor = conn.cursor()

        # ❌ VULNERABLE: concatenación directa
        query = f"SELECT * FROM usuarios WHERE usuario='{user}' AND password='{pwd}'"
        cursor.execute(query)

        result = cursor.fetchone()

        if result:
            session["user"] = user
            return redirect("/sugerencias")

    return render_template("login.html")


# =========================
# SUGERENCIAS (XSS)
# =========================
@app.route("/sugerencias", methods=["GET", "POST"])
def sugerencias():

    if "user" not in session:
        return redirect("/")

    conn = get_connection()
    cursor = conn.cursor()

    if request.method == "POST":
        mensaje = request.form["mensaje"]

        # ❌ VULNERABLE A XSS
        cursor.execute(f"INSERT INTO sugerencias (mensaje) VALUES ('{mensaje}')")
        conn.commit()

    cursor.execute("SELECT mensaje FROM sugerencias")
    datos = cursor.fetchall()

    return render_template("sugerencias.html", datos=datos)


if __name__ == "__main__":
    app.run(debug=True)
