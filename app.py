from flask import Flask, render_template, request

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/buscar', methods=["GET", "POST"])
def buscar():
    termino = (request.form.get("termino") or request.args.get("termino") or "").strip()
    if not termino:
        return render_template("index.html", resultados=[], termino="", mostrar_modal=False)

    base_datos = ["Shader UShader", "BSL Shader", "OptiFine", "Faithful", "Producto X"]
    resultados = [item for item in base_datos if termino.lower() in item.lower()]
    return render_template("index.html", resultados=resultados, termino=termino, mostrar_modal=bool(resultados))

# Resto de rutas...
@app.route('/registrar', methods=["GET", "POST"])
def registrar():
    if request.method == "POST":
        nombre = request.form["nombre"]
        correo = request.form["correo"]
        password = request.form["password"]
        confirmar = request.form["confirmar"]

        if password != confirmar:
            mensaje = "Las contraseñas no coinciden."
            return render_template("registrar.html", mensaje=mensaje)

        # Aquí guardarías en tu base de datos (ejemplo simple):
        # db.insert_user(nombre, correo, password_hash)
        mensaje = f"¡Cuenta creada exitosamente, {nombre}!"
        return render_template("registrar.html", mensaje=mensaje)

    return render_template("registrar.html")


@app.route('/respuesta', methods=["GET","POST"])
def respuesta():
    if request.method=="POST":
        n1=int(request.form["num1"])
        n2=int(request.form["num2"])
        sum= n1+n2
        return render_template('cuenta.html', resp=sum)

@app.route('/juegos')
def juegos():
    return render_template('juegos.html')

@app.route('/noticias')
def noticias():
    return render_template('noticias.html')

@app.route('/tienda')
def tienda():
    return render_template('tienda.html')

@app.route('/soporteTecnico')
def soporteTecnico():
    return render_template('soporteTecnico.html')  # nombre igual al fichero que dijiste

if __name__ == '__main__':
    app.run(debug=True)
