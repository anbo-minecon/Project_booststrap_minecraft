# app.py (versión corregida y más robusta)
from flask import Flask, render_template, request, jsonify, url_for, make_response, flash, redirect
import os
import json

app = Flask(__name__)

# NECESARIO si vas a usar flash() o sesiones
app.secret_key = os.environ.get('FLASK_SECRET') or 'cambia-esto-por-una-clave-secreta'

# ---------- RUTAS BÁSICAS ----------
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

@app.route('/registrar', methods=["GET", "POST"])
def registrar():
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        correo = request.form.get("correo", "").strip()
        password = request.form.get("password", "")
        confirmar = request.form.get("confirmar", "")

        if password != confirmar:
            mensaje = "Las contraseñas no coinciden."
            return render_template("registrar.html", mensaje=mensaje)

        # Aquí guardarías en tu base de datos (ejemplo simple)
        mensaje = f"¡Cuenta creada exitosamente, {nombre}!"
        return render_template("registrar.html", mensaje=mensaje)

    return render_template("registrar.html")

@app.route('/respuesta', methods=["GET","POST"])
def respuesta():
    if request.method == "POST":
        try:
            n1 = int(request.form.get("num1", 0))
            n2 = int(request.form.get("num2", 0))
            suma = n1 + n2
        except ValueError:
            suma = None
        return render_template('cuenta.html', resp=suma)
    return render_template('cuenta.html')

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
    return render_template('soporteTecnico.html')


# ---------- PORTAL BUILDER ----------
@app.route('/portal_builder', methods=['GET','POST'])
def portal_builder():
    resultado = None
    datos = {}
    if request.method == 'POST':
        try:
            interior_w = int(request.form.get('interior_w') or 2)
            interior_h = int(request.form.get('interior_h') or 3)
            outer_w = interior_w + 2
            outer_h = interior_h + 2
            obsidiana = 2 * (outer_w + outer_h) - 4
            es_estandar = (interior_w == 2 and interior_h == 3)

            grid = []
            for r in range(outer_h):
                fila = []
                for c in range(outer_w):
                    if r == 0 or r == outer_h - 1 or c == 0 or c == outer_w - 1:
                        fila.append('F')
                    else:
                        fila.append('.')
                grid.append(fila)

            resultado = {
                'interior_w': interior_w,
                'interior_h': interior_h,
                'outer_w': outer_w,
                'outer_h': outer_h,
                'obsidiana': obsidiana,
                'es_estandar': es_estandar,
                'grid': grid,
                'mensaje': f'Necesitas {obsidiana} bloques de obsidiana para un marco de {outer_w}×{outer_h} (interior {interior_w}×{interior_h}).'
            }
            datos = request.form.to_dict()
        except ValueError:
            resultado = {'error': 'Introduce números enteros válidos.'}
        except Exception as e:
            print("Error en portal_builder:", e)
            resultado = {'error': 'Ocurrió un error inesperado.'}

    return render_template('portal_builder.html', resultado=resultado, datos=datos)


# ---------- Helpers para simulaciones (static/data) ----------
def get_sim_file():
    data_dir = os.path.join(app.root_path, 'static', 'data')
    os.makedirs(data_dir, exist_ok=True)
    return os.path.join(data_dir, 'simulations.json')


# Guardar simulación (POST JSON)
@app.route('/durabilidad_save', methods=['POST'])
def durabilidad_save():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({'ok': False, 'error': 'No JSON recibido'}), 400

    save_item = {
        'nombre': data.get('nombre') or 'sin_nombre',
        'fecha': data.get('fecha') or None,
        'durabilidad_inicial': data.get('durabilidad_inicial'),
        'consumo': data.get('consumo'),
        'usos': data.get('usos'),
        'registro_len': len(data.get('registro', [])),
        'registro_sample': data.get('registro', [])[:50],
        'full_registro': data.get('registro') if data.get('guardar_full') else None
    }

    fname = get_sim_file()
    try:
        if os.path.exists(fname):
            with open(fname, 'r', encoding='utf-8') as f:
                try:
                    arr = json.load(f) or []
                    if not isinstance(arr, list):
                        arr = []
                except json.JSONDecodeError:
                    print("simulations.json no válido -> se reinicia array")
                    arr = []
        else:
            arr = []
    except Exception as e:
        print("Error leyendo simulations.json:", e)
        arr = []

    arr.append(save_item)
    try:
        with open(fname, 'w', encoding='utf-8') as f:
            json.dump(arr, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print("Error guardando simulations.json:", e)
        return jsonify({'ok': False, 'error': str(e)}), 500

    return jsonify({'ok': True, 'msg': 'Simulación guardada', 'saved_item': {'nombre': save_item['nombre'], 'usos': save_item['usos']}}), 200

# Listar simulaciones
@app.route('/simulaciones', methods=['GET'])
def simulaciones():
    fname = get_sim_file()
    sims = []
    try:
        if os.path.exists(fname):
            with open(fname, 'r', encoding='utf-8') as f:
                try:
                    sims = json.load(f) or []
                except json.JSONDecodeError:
                    print("simulations.json corrupto -> se ignora")
                    sims = []
    except Exception as e:
        print("Error leyendo simulations.json:", e)
        sims = []

    # Preserializar preview para evitar problemas con tojson en algunas versiones de Jinja
    for sim in sims:
        try:
            sample = sim.get('registro_sample')
            sim['registro_sample_json'] = json.dumps(sample, ensure_ascii=False, indent=2) if sample else None
        except Exception:
            sim['registro_sample_json'] = None

    return render_template('simulaciones.html', simulations=sims)


# Descargar una simulación (por índice)
@app.route('/simulaciones/download/<int:idx>', methods=['GET'])
def simulaciones_download(idx):
    fname = get_sim_file()
    try:
        with open(fname, 'r', encoding='utf-8') as f:
            try:
                arr = json.load(f) or []
            except json.JSONDecodeError:
                arr = []
    except Exception as e:
        print("Error leyendo simulations.json:", e)
        arr = []

    if idx < 0 or idx >= len(arr):
        return redirect(url_for('simulaciones'))

    item = arr[idx]
    payload = json.dumps(item, ensure_ascii=False, indent=2)
    resp = make_response(payload)
    resp.headers['Content-Type'] = 'application/json; charset=utf-8'
    resp.headers['Content-Disposition'] = f"attachment; filename=simulacion_{idx}.json"
    return resp


# Borrar una simulación por índice (POST)
@app.route('/simulaciones/delete/<int:idx>', methods=['POST'])
def simulaciones_delete(idx):
    fname = get_sim_file()
    try:
        if os.path.exists(fname):
            with open(fname, 'r', encoding='utf-8') as f:
                try:
                    arr = json.load(f) or []
                except json.JSONDecodeError:
                    arr = []
        else:
            arr = []
    except Exception as e:
        print("Error leyendo simulations.json:", e)
        arr = []

    if 0 <= idx < len(arr):
        arr.pop(idx)
        try:
            with open(fname, 'w', encoding='utf-8') as f:
                json.dump(arr, f, ensure_ascii=False, indent=2)
            try:
                flash('Simulación eliminada.', 'success')
            except Exception:
                pass
        except Exception as e:
            print("Error guardando simulations.json:", e)

    return redirect(url_for('simulaciones'))

# -----------------------
# Página del simulador de durabilidad
# -----------------------
@app.route('/durabilidad_sim', methods=['GET'])
def durabilidad_sim():
    """Muestra el simulador de durabilidad de ítems de Minecraft."""
    return render_template('durabilidad.html')

if __name__ == '__main__':
    # Ejecuta en modo debug local
    app.run(debug=True)
