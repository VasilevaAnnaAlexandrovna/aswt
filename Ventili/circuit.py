"""
circuit.py - Классы для логических вентилей и схем
"""

class LogicGate:
    """Базовый класс для всех логических вентилей"""
    def __init__(self, name, gate_type):
        self.name = name
        self.type = gate_type
        self.value = 0
        self.inputs = []
        self.output = None
        
    def calculate(self):
        """Вычисляет значение вентиля"""
        if self.type == "INPUT":
            return self.value
        elif self.type == "AND":
            if len(self.inputs) >= 2:
                return 1 if self.inputs[0].calculate() and self.inputs[1].calculate() else 0
        elif self.type == "OR":
            if len(self.inputs) >= 2:
                return 1 if self.inputs[0].calculate() or self.inputs[1].calculate() else 0
        elif self.type == "NOT":
            if len(self.inputs) >= 1:
                return 1 if self.inputs[0].calculate() == 0 else 0
        elif self.type == "OUTPUT":
            if len(self.inputs) >= 1:
                return self.inputs[0].calculate()
        return 0
    
    def set_inputs(self, *inputs):
        """Устанавливает входные вентили"""
        self.inputs = list(inputs)
    
    def set_value(self, value):
        """Устанавливает значение (только для INPUT)"""
        if self.type == "INPUT":
            self.value = value
            return True
        return False
    
    def __str__(self):
        return f"{self.type}({self.name}) = {self.value}"


class Circuit:
    """Класс для управления всей схемой"""
    def __init__(self):
        self.gates = {}
        self.inputs = {}
        self.outputs = {}
        
    def add_gate(self, gate):
        """Добавляет вентиль в схему"""
        self.gates[gate.name] = gate
        
        if gate.type == "INPUT":
            self.inputs[gate.name] = gate
        elif gate.type == "OUTPUT":
            self.outputs[gate.name] = gate
            
    def connect(self, from_gate_name, to_gate_name):
        """Соединяет выход одного вентиля со входом другого"""
        if from_gate_name in self.gates and to_gate_name in self.gates:
            to_gate = self.gates[to_gate_name]
            from_gate = self.gates[from_gate_name]
            to_gate.inputs.append(from_gate)
            return True
        return False
    
    def calculate(self):
        """Вычисляет значения всех вентилей в схеме"""
        results = {}
        for name, gate in self.gates.items():
            results[name] = gate.calculate()
        return results
    
    def generate_truth_table(self):
        """Генерирует таблицу истинности для схемы"""
        if not self.inputs:
            return []
        
        # Получаем имена входных вентилей
        input_names = list(self.inputs.keys())
        output_names = list(self.outputs.keys())
        
        if not output_names:
            return []
        
        # Количество входов
        n = len(input_names)
        truth_table = []
        
        # Генерируем все комбинации входов (0/1)
        for i in range(2**n):
            row = {}
            
            # Устанавливаем значения входов
            for j, input_name in enumerate(input_names):
                # Получаем бит для этого входа
                bit = (i >> (n - 1 - j)) & 1
                self.inputs[input_name].set_value(bit)
                row[input_name] = bit
            
            # Вычисляем схему
            results = self.calculate()
            
            # Добавляем выходные значения
            for output_name in output_names:
                row[output_name] = results.get(output_name, 0)
            
            truth_table.append(row)
        
        return truth_table
    
    def create_example_circuit(self):
        """Создает примерную схему: NOT(A) AND B OR C"""
        # Очищаем схему
        self.gates.clear()
        self.inputs.clear()
        self.outputs.clear()
        
        # Создаем вентили
        A = LogicGate("A", "INPUT")
        B = LogicGate("B", "INPUT")
        C = LogicGate("C", "INPUT")
        NOT1 = LogicGate("NOT1", "NOT")
        AND1 = LogicGate("AND1", "AND")
        OR1 = LogicGate("OR1", "OR")
        OUT1 = LogicGate("OUT1", "OUTPUT")
        
        # Добавляем в схему
        for gate in [A, B, C, NOT1, AND1, OR1, OUT1]:
            self.add_gate(gate)
        
        # Соединяем вентили
        self.connect("A", "NOT1")
        self.connect("NOT1", "AND1")
        self.connect("B", "AND1")
        self.connect("AND1", "OR1")
        self.connect("C", "OR1")
        self.connect("OR1", "OUT1")
        
        # Устанавливаем значения как на картинке
        A.set_value(0)  # A = 0
        B.set_value(1)  # B = 1
        C.set_value(0)  # C = 0
        
        return self