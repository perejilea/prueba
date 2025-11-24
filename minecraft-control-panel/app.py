from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import requests
import os
from datetime import datetime

app = Flask(__name__, static_folder='static')
CORS(app)

# Configuración - DEBES CAMBIAR ESTOS VALORES
GITHUB_TOKEN = os.environ.get('GITHUB_TOKEN', 'TU_TOKEN_AQUI')
CODESPACE_NAME = os.environ.get('CODESPACE_NAME', 'TU_CODESPACE_NAME_AQUI')

# Headers para GitHub API
HEADERS = {
    "Authorization": f"token {GITHUB_TOKEN}",
    "Accept": "application/vnd.github.v3+json"
}

def log_accion(accion, resultado):
    """Log de acciones para debugging"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {accion}: {resultado}")

@app.route('/')
def index():
    """Servir la página HTML"""
    return send_from_directory('static', 'index.html')

@app.route('/api/start', methods=['POST'])
def start_codespace():
    """Encender el Codespace"""
    try:
        url = f"https://api.github.com/user/codespaces/{CODESPACE_NAME}/start"
        
        log_accion("START", "Enviando petición a GitHub API...")
        response = requests.post(url, headers=HEADERS, timeout=30)
        
        if response.status_code == 200:
            log_accion("START", "✅ Codespace encendido exitosamente")
            return jsonify({
                "success": True,
                "message": "✅ Codespace encendido. Espera 30-60 segundos antes de conectarte.",
                "status": "starting"
            })
        elif response.status_code == 304:
            log_accion("START", "⚠️ Codespace ya estaba encendido")
            return jsonify({
                "success": True,
                "message": "⚠️ El Codespace ya estaba encendido",
                "status": "running"
            })
        else:
            log_accion("START", f"❌ Error {response.status_code}: {response.text}")
            return jsonify({
                "success": False,
                "message": f"❌ Error al encender: {response.status_code}",
                "status": "error"
            }), 500
    
    except requests.exceptions.Timeout:
        log_accion("START", "❌ Timeout en la petición")
        return jsonify({
            "success": False,
            "message": "❌ Timeout: La petición tardó demasiado",
            "status": "error"
        }), 504
    
    except Exception as e:
        log_accion("START", f"❌ Error: {str(e)}")
        return jsonify({
            "success": False,
            "message": f"❌ Error: {str(e)}",
            "status": "error"
        }), 500

@app.route('/api/stop', methods=['POST'])
def stop_codespace():
    """Apagar el Codespace"""
    try:
        url = f"https://api.github.com/user/codespaces/{CODESPACE_NAME}/stop"
        
        log_accion("STOP", "Enviando petición a GitHub API...")
        response = requests.post(url, headers=HEADERS, timeout=30)
        
        if response.status_code == 200:
            log_accion("STOP", "✅ Codespace apagado exitosamente")
            return jsonify({
                "success": True,
                "message": "✅ Codespace apagado correctamente",
                "status": "stopped"
            })
        else:
            log_accion("STOP", f"❌ Error {response.status_code}: {response.text}")
            return jsonify({
                "success": False,
                "message": f"❌ Error al apagar: {response.status_code}",
                "status": "error"
            }), 500
    
    except requests.exceptions.Timeout:
        log_accion("STOP", "❌ Timeout en la petición")
        return jsonify({
            "success": False,
            "message": "❌ Timeout: La petición tardó demasiado",
            "status": "error"
        }), 504
    
    except Exception as e:
        log_accion("STOP", f"❌ Error: {str(e)}")
        return jsonify({
            "success": False,
            "message": f"❌ Error: {str(e)}",
            "status": "error"
        }), 500

@app.route('/api/status', methods=['GET'])
def get_status():
    """Obtener estado del Codespace"""
    try:
        url = f"https://api.github.com/user/codespaces/{CODESPACE_NAME}"
        
        response = requests.get(url, headers=HEADERS, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            state = data.get('state', 'Unknown')
            
            # Mapear estados
            status_map = {
                'Available': '🟢 Online',
                'Shutdown': '🔴 Apagado',
                'Starting': '🟡 Iniciando...',
                'Stopping': '🟡 Apagando...',
                'Unknown': '⚪ Desconocido'
            }
            
            status_text = status_map.get(state, f'⚪ {state}')
            
            log_accion("STATUS", f"Estado: {state}")
            
            return jsonify({
                "success": True,
                "status": state.lower(),
                "status_text": status_text,
                "machine": data.get('machine', {}).get('display_name', 'N/A'),
                "last_used": data.get('last_used_at', 'N/A')
            })
        else:
            log_accion("STATUS", f"❌ Error {response.status_code}")
            return jsonify({
                "success": False,
                "status": "error",
                "status_text": "❌ Error al consultar",
                "message": f"Error: {response.status_code}"
            }), 500
    
    except requests.exceptions.Timeout:
        return jsonify({
            "success": False,
            "status": "error",
            "status_text": "❌ Timeout",
            "message": "Timeout al consultar estado"
        }), 504
    
    except Exception as e:
        log_accion("STATUS", f"❌ Error: {str(e)}")
        return jsonify({
            "success": False,
            "status": "error",
            "status_text": "❌ Error",
            "message": str(e)
        }), 500

@app.route('/health')
def health():
    """Endpoint para verificar que el servidor está vivo"""
    return jsonify({"status": "ok", "timestamp": datetime.now().isoformat()})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 10000))
    print(f"🚀 Servidor iniciado en puerto {port}")
    print(f"📝 GITHUB_TOKEN configurado: {'✅ Sí' if GITHUB_TOKEN != 'TU_TOKEN_AQUI' else '❌ NO'}")
    print(f"📝 CODESPACE_NAME configurado: {'✅ Sí' if CODESPACE_NAME != 'TU_CODESPACE_NAME_AQUI' else '❌ NO'}")
    app.run(host='0.0.0.0', port=port, debug=False)