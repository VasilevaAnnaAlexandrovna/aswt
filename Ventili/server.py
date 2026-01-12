"""
server.py - Веб-сервер для симулятора
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import json
from circuit import Circuit, LogicGate

# Глобальная схема (для простоты храним в памяти)
current_circuit = Circuit()

class RequestHandler(BaseHTTPRequestHandler):
    """Обработчик HTTP запросов"""
    
    def do_GET(self):
        """Обработка GET запросов"""
        if self.path == '/':
            # Отдаем HTML файл
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            
            try:
                with open('index.html', 'r', encoding='utf-8') as f:
                    html_content = f.read()
                self.wfile.write(html_content.encode('utf-8'))
            except:
                self.send_error(404, "File not found")
            
        elif self.path == '/api/circuit':
            # Отдаем текущее состояние схемы
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            # Получаем все вентили
            gates_data = []
            for name, gate in current_circuit.gates.items():
                gates_data.append({
                    'name': gate.name,
                    'type': gate.type,
                    'value': gate.value,
                    'inputs': [inp.name for inp in gate.inputs]
                })
            
            response = {
                'gates': gates_data,
                'inputs': list(current_circuit.inputs.keys()),
                'outputs': list(current_circuit.outputs.keys())
            }
            
            self.wfile.write(json.dumps(response).encode('utf-8'))
            
        elif self.path == '/api/truth_table':
            # Отдаем таблицу истинности
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            truth_table = current_circuit.generate_truth_table()
            self.wfile.write(json.dumps(truth_table).encode('utf-8'))
            
        else:
            self.send_error(404)
    
    def do_POST(self):
        """Обработка POST запросов"""
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length) if content_length > 0 else b'{}'
        
        try:
            data = json.loads(post_data.decode('utf-8'))
        except:
            data = {}
        
        if self.path == '/api/add_gate':
            # Добавление нового вентиля
            gate_type = data.get('type')
            gate_name = data.get('name', gate_type)
            
            # Создаем вентиль
            gate = LogicGate(gate_name, gate_type)
            current_circuit.add_gate(gate)
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({'success': True, 'gate': gate.name}).encode())
            
        elif self.path == '/api/connect':
            # Соединение вентилей
            from_gate = data.get('from')
            to_gate = data.get('to')
            
            success = current_circuit.connect(from_gate, to_gate)
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({'success': success}).encode())
            
        elif self.path == '/api/set_value':
            # Установка значения входа
            gate_name = data.get('gate')
            value = data.get('value')
            
            success = False
            if gate_name in current_circuit.gates:
                success = current_circuit.gates[gate_name].set_value(value)
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({'success': success}).encode())
            
        elif self.path == '/api/calculate':
            # Вычисление схемы
            results = current_circuit.calculate()
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({'results': results}).encode())
            
        elif self.path == '/api/reset':
            # Сброс схемы к примеру
            current_circuit.create_example_circuit()
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({'success': True}).encode())
            
        else:
            self.send_error(404)
    
    def do_OPTIONS(self):
        """Обработка OPTIONS запросов для CORS"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()


def run_server(port=8000):
    """Запуск веб-сервера"""
    current_circuit.create_example_circuit()
    
    server_address = ('', port)
    httpd = HTTPServer(server_address, RequestHandler)
    print(f"🚀 Сервер запущен на http://localhost:{port}")
    print("🌐 Откройте в браузере: http://localhost:8000")
    print("⏹️  Для остановки нажмите Ctrl+C")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Сервер остановлен")


if __name__ == '__main__':
    run_server()