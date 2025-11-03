# interpreter.py
# Interpretador para Waterfall

import heapq
import os
import json
import base64
import hashlib
import secrets
from parser import (Assignment, BinaryOp, Number, Variable, String, Boolean, Array, Dictionary, Tuple,
                   IfStatement, WhileLoop, ForLoop, ForEachLoop, Block, FunctionDef, FunctionCall, 
                   ReturnStatement, ArrayAccess, UnaryOp, BreakStatement, ContinueStatement, 
                   MethodCall, PointerAssignment, SwitchStatement, CaseClause, TernaryOp, ConstantDeclaration,
                   ClassDef, InterfaceDef, MethodDef, PropertyDef, ConstructorDef, NewExpression, 
                   ThisExpression, SuperExpression, InstanceofExpression, PropertyAccess,
                   TryStatement, CatchBlock, FinallyBlock, ThrowStatement,
                   ImportStatement, ExportStatement, ModuleDeclaration, ListComprehension, LambdaExpression)

# Classes para sistema de exceções
class WaterfallException(Exception):
    """Classe base para exceções Waterfall"""
    def __init__(self, message="", exception_type="Exception"):
        super().__init__(message)
        self.message = message
        self.exception_type = exception_type
        
    def __str__(self):
        return f"{self.exception_type}: {self.message}"

class WaterfallRuntimeError(WaterfallException):
    def __init__(self, message=""):
        super().__init__(message, "RuntimeError")

class WaterfallDivisionByZeroError(WaterfallException):
    def __init__(self, message="Division by zero"):
        super().__init__(message, "DivisionByZeroError")

class WaterfallIndexError(WaterfallException):
    def __init__(self, message=""):
        super().__init__(message, "IndexError")

class WaterfallNullPointerError(WaterfallException):
    def __init__(self, message=""):
        super().__init__(message, "NullPointerError")

class WaterfallCustomException(WaterfallException):
    def __init__(self, message="", exception_type="CustomException"):
        super().__init__(message, exception_type)

class WaterfallExceptionObject:
    """Objeto de exceção acessível em Waterfall"""
    def __init__(self, exception_type, message):
        self.type = exception_type
        self.message = message
        
    def get_property(self, name):
        if name == "type":
            return self.type
        elif name == "message":
            return self.message
        else:
            raise AttributeError(f"Exceção não possui propriedade '{name}'")

class WaterfallModule:
    """Representa um módulo Waterfall"""
    def __init__(self, name, file_path=None):
        self.name = name
        self.file_path = file_path
        self.exports = {}  # Itens exportados do módulo
        self.variables = {}  # Variáveis do módulo
        self.functions = {}  # Funções do módulo
        self.classes = {}  # Classes do módulo
        self.interfaces = {}  # Interfaces do módulo
        self.is_loaded = False
        
    def add_export(self, name, value):
        """Adiciona um item aos exports do módulo"""
        self.exports[name] = value
        
    def get_export(self, name):
        """Obtém um item exportado do módulo"""
        if name in self.exports:
            return self.exports[name]
        else:
            raise AttributeError(f"Módulo '{self.name}' não exporta '{name}'")
            
    def get_all_exports(self):
        """Retorna todos os exports do módulo"""
        return self.exports.copy()

class ModuleManager:
    """Gerenciador de módulos para Waterfall"""
    def __init__(self):
        self.modules = {}  # Módulos carregados
        self.module_paths = [".", "modules", "lib"]  # Caminhos de busca
        
    def add_module_path(self, path):
        """Adiciona um caminho de busca para módulos"""
        if path not in self.module_paths:
            self.module_paths.append(path)
            
    def find_module_file(self, module_path):
        """Encontra o arquivo do módulo nos caminhos de busca"""
        import os
        
        # Se é um caminho absoluto, use diretamente
        if os.path.isabs(module_path):
            if os.path.exists(module_path):
                return module_path
            if os.path.exists(module_path + ".wt"):
                return module_path + ".wt"
            return None
            
        # Busca nos caminhos relativos
        for base_path in self.module_paths:
            # Tenta com extensão .wt
            full_path = os.path.join(base_path, module_path + ".wt")
            if os.path.exists(full_path):
                return full_path
                
            # Tenta sem extensão
            full_path = os.path.join(base_path, module_path)
            if os.path.exists(full_path):
                return full_path
                
        return None
        
    def load_module(self, module_path, interpreter_instance):
        """Carrega um módulo"""
        # Verifica se já está carregado
        if module_path in self.modules and self.modules[module_path].is_loaded:
            return self.modules[module_path]
            
        # Encontra o arquivo
        file_path = self.find_module_file(module_path)
        if not file_path:
            raise ImportError(f"Módulo '{module_path}' não encontrado")
            
        # Cria o módulo
        module = WaterfallModule(module_path, file_path)
        self.modules[module_path] = module
        
        # Carrega e executa o arquivo
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                module_code = f.read()
                
            # Parse e execução do módulo
            from lexer import tokenize
            from parser import parse
            
            tokens = list(tokenize(module_code))
            ast = parse(tokens)
            
            # Cria contexto isolado para o módulo
            old_module = interpreter_instance.current_module
            interpreter_instance.current_module = module
            
            # Salva estado atual
            old_vars = interpreter_instance.variables.copy()
            old_funcs = interpreter_instance.functions.copy()
            old_classes = interpreter_instance.classes.copy()
            old_interfaces = interpreter_instance.interfaces.copy()
            
            try:
                # Executa o módulo
                interpreter_instance.interpret(ast)
                
                # Copia definições do módulo
                module.variables = interpreter_instance.variables.copy()
                module.functions = interpreter_instance.functions.copy()
                module.classes = interpreter_instance.classes.copy()
                module.interfaces = interpreter_instance.interfaces.copy()
                
                module.is_loaded = True
                
            finally:
                # Restaura estado
                interpreter_instance.variables = old_vars
                interpreter_instance.functions = old_funcs
                interpreter_instance.classes = old_classes
                interpreter_instance.interfaces = old_interfaces
                interpreter_instance.current_module = old_module
                
            return module
            
        except Exception as e:
            raise ImportError(f"Erro ao carregar módulo '{module_path}': {str(e)}")
    
    def get_module(self, module_path):
        """Obtém um módulo carregado"""
        return self.modules.get(module_path)
        
    def import_module(self, module_name, current_module=None):
        """Importa um módulo (verifica primeiro nos módulos definidos em tempo de execução)"""
        # Primeiro, verifica se é um módulo já definido no interpreter atual
        if module_name in self.modules:
            return self.modules[module_name]
        
        # Se não encontrou, tenta carregar de arquivo
        # Por agora, vamos assumir que módulos inline não precisam de arquivo
        raise ImportError(f"Módulo '{module_name}' não encontrado")

# Importar motor gráfico
try:
    from graphics_engine import (WaterfallWindow, WaterfallSprite, WaterfallSound, WaterfallInput, 
                                WaterfallColor, get_current_window, set_current_window)
    GRAPHICS_AVAILABLE = True
except ImportError as e:
    GRAPHICS_AVAILABLE = False
    
    # Classes dummy para quando Pygame não estiver disponível
    class WaterfallWindow:
        def __init__(self, *args, **kwargs): pass
        def create(self): return False
        def close(self): pass
        def run(self): pass
        def draw_rect(self, *args): pass
        def draw_circle(self, *args): pass
        def draw_line(self, *args): pass
        def draw_text(self, *args): pass
    
    class WaterfallSprite:
        def __init__(self, *args, **kwargs): pass
    
    class WaterfallSound:
        def __init__(self): pass
    
    class WaterfallColor:
        @staticmethod
        def from_name(name): return (255, 255, 255)
    
    def get_current_window(): return None
    def set_current_window(window): pass

class ReturnException(Exception):
    def __init__(self, value):
        self.value = value

class BreakException(Exception):
    pass

class ContinueException(Exception):
    pass

# === LAMBDA FUNCTIONS ===

class WaterfallLambda:
    """Representa uma função lambda/anônima"""
    def __init__(self, params, body, interpreter):
        self.params = params  # Lista de nomes de parâmetros
        self.body = body      # Expressão do corpo
        self.interpreter = interpreter
        self.closure = {}     # Captura variáveis do escopo
        
        # Captura o escopo atual (closure)
        for var_name, var_value in interpreter.variables.items():
            self.closure[var_name] = var_value
    
    def call(self, args):
        """Executa a lambda com os argumentos fornecidos"""
        if len(args) != len(self.params):
            raise TypeError(f"Lambda espera {len(self.params)} argumentos, mas {len(args)} foram fornecidos")
        
        # Salva o estado atual
        old_vars = self.interpreter.variables.copy()
        
        try:
            # Restaura o closure
            self.interpreter.variables.update(self.closure)
            
            # Define os parâmetros
            for param, arg in zip(self.params, args):
                self.interpreter.variables[param] = arg
            
            # Executa o corpo da lambda
            result = self.interpreter.visit(self.body)
            return result
            
        finally:
            # Restaura o estado original
            self.interpreter.variables = old_vars

# === CLASSES PARA ORIENTAÇÃO A OBJETOS ===

class WaterfallClass:
    """Representa uma classe definida pelo usuário"""
    def __init__(self, name, superclass=None, interfaces=None, methods=None, properties=None, 
                 constructor=None, is_abstract=False, interpreter=None):
        self.name = name
        self.superclass = superclass  # Referência para a classe pai
        self.interfaces = interfaces or []
        self.methods = methods or {}  # {nome: MethodDef}
        self.properties = properties or {}  # {nome: PropertyDef}
        self.constructor = constructor
        self.is_abstract = is_abstract
        self.interpreter = interpreter
        self.static_properties = {}  # Propriedades estáticas
        
    def create_instance(self, args=None):
        """Cria uma nova instância da classe"""
        if self.is_abstract:
            raise RuntimeError(f"Não é possível instanciar classe abstrata '{self.name}'")
        
        instance = WaterfallObject(self)
        
        # Inicializar propriedades da classe pai
        if self.superclass:
            # Não chama automaticamente o construtor pai - será chamado por super() se necessário
            pass
        
        # Inicializar propriedades próprias
        for prop_name, prop_def in self.properties.items():
            if not prop_def.is_static:
                if prop_def.value is not None:
                    # Avaliar valor padrão no contexto da instância
                    old_context = self.interpreter.current_instance
                    self.interpreter.current_instance = instance
                    try:
                        instance.properties[prop_name] = self.interpreter.visit(prop_def.value)
                    finally:
                        self.interpreter.current_instance = old_context
                else:
                    instance.properties[prop_name] = None
        
        # Chamar construtor se existe
        if self.constructor:
            self.call_constructor(instance, args or [])
        elif args:
            # Se não há construtor mas foram passados argumentos, erro
            raise RuntimeError(f"Classe '{self.name}' não tem construtor mas recebeu argumentos")
            
        return instance
    
    def call_constructor(self, instance, args):
        """Chama o construtor da classe"""
        if len(args) != len(self.constructor.params):
            raise RuntimeError(f"Construtor de '{self.name}' espera {len(self.constructor.params)} argumentos, recebeu {len(args)}")
        
        # Criar escopo para o construtor
        old_vars = self.interpreter.variables.copy()
        old_instance = self.interpreter.current_instance
        
        try:
            # Definir parâmetros
            for param, arg in zip(self.constructor.params, args):
                self.interpreter.variables[param] = arg
            
            # Definir contexto da instância
            self.interpreter.current_instance = instance
            
            # Executar corpo do construtor
            if self.constructor.body:
                self.interpreter.visit(self.constructor.body)
                
        except ReturnException:
            # Construtor não deve ter return, mas se tiver, ignorar
            pass
        finally:
            # Restaurar escopo
            self.interpreter.variables = old_vars
            self.interpreter.current_instance = old_instance
    
    def get_method(self, name):
        """Busca um método na classe ou classes pai"""
        if name in self.methods:
            return self.methods[name]
        elif self.superclass:
            return self.superclass.get_method(name)
        return None
    
    def implements_interface(self, interface_name):
        """Verifica se a classe implementa uma interface"""
        if interface_name in [iface.name for iface in self.interfaces]:
            return True
        if self.superclass:
            return self.superclass.implements_interface(interface_name)
        return False

class WaterfallInterface:
    """Representa uma interface"""
    def __init__(self, name, methods=None):
        self.name = name
        self.methods = methods or {}  # {nome: MethodDef}

class WaterfallObject:
    """Representa uma instância de uma classe"""
    def __init__(self, class_def):
        self.class_def = class_def
        self.properties = {}  # Propriedades da instância
    
    def get_property(self, name):
        """Obtém uma propriedade da instância"""
        if name in self.properties:
            return self.properties[name]
        
        # Buscar propriedade estática na classe
        if name in self.class_def.properties:
            prop_def = self.class_def.properties[name]
            if prop_def.is_static:
                if name in self.class_def.static_properties:
                    return self.class_def.static_properties[name]
                else:
                    # Avaliar valor padrão estático
                    if prop_def.value is not None:
                        value = self.class_def.interpreter.visit(prop_def.value)
                        self.class_def.static_properties[name] = value
                        return value
                    return None
        
        raise AttributeError(f"Propriedade '{name}' não encontrada em '{self.class_def.name}'")
    
    def set_property(self, name, value):
        """Define uma propriedade da instância"""
        if name in self.class_def.properties:
            prop_def = self.class_def.properties[name]
            if prop_def.is_static:
                self.class_def.static_properties[name] = value
            else:
                self.properties[name] = value
        else:
            # Propriedade dinâmica
            self.properties[name] = value
    
    def call_method(self, method_name, args, interpreter):
        """Chama um método da instância"""
        method_def = self.class_def.get_method(method_name)
        if not method_def:
            raise AttributeError(f"Método '{method_name}' não encontrado em '{self.class_def.name}'")
        
        if method_def.is_abstract:
            raise RuntimeError(f"Não é possível chamar método abstrato '{method_name}'")
        
        if len(args) != len(method_def.params):
            raise RuntimeError(f"Método '{method_name}' espera {len(method_def.params)} argumentos, recebeu {len(args)}")
        
        # Criar escopo para o método
        old_vars = interpreter.variables.copy()
        old_instance = interpreter.current_instance
        
        try:
            # Definir parâmetros
            for param, arg in zip(method_def.params, args):
                interpreter.variables[param] = arg
            
            # Definir contexto da instância (se não for método estático)
            if not method_def.is_static:
                interpreter.current_instance = self
            
            # Executar corpo do método
            if method_def.body:
                result = interpreter.visit(method_def.body)
                return result
            else:
                return None
                
        except ReturnException as e:
            return e.value
        finally:
            # Restaurar escopo
            interpreter.variables = old_vars
            interpreter.current_instance = old_instance
    
    def isinstance_of(self, class_name):
        """Verifica se o objeto é instância de uma classe"""
        current_class = self.class_def
        while current_class:
            if current_class.name == class_name:
                return True
            current_class = current_class.superclass
        return False

class PointerVariable:
    """Classe para representar uma variável ponteiro que sempre avalia sua expressão"""
    def __init__(self, expression, interpreter):
        self.expression = expression
        self.interpreter = interpreter
    
    def get_value(self):
        """Avalia a expressão sempre que o valor é solicitado"""
        return self.interpreter.visit(self.expression)

# Estruturas de Dados Nativas

class WaterfallStack:
    """Pilha (Stack) com operações push/pop"""
    def __init__(self):
        self.items = []
    
    def push(self, item):
        self.items.append(item)
        return self
    
    def pop(self):
        if self.is_empty():
            raise IndexError("pop from empty stack")
        return self.items.pop()
    
    def peek(self):
        if self.is_empty():
            raise IndexError("peek from empty stack")
        return self.items[-1]
    
    def is_empty(self):
        return len(self.items) == 0
    
    def size(self):
        return len(self.items)
    
    def view(self):
        return f"Stack: {self.items}"

class WaterfallQueue:
    """Fila (Queue) FIFO com operações enqueue/dequeue"""
    def __init__(self):
        self.items = []
    
    def enqueue(self, item):
        self.items.append(item)
        return self
    
    def dequeue(self):
        if self.is_empty():
            raise IndexError("dequeue from empty queue")
        return self.items.pop(0)
    
    def front(self):
        if self.is_empty():
            raise IndexError("front from empty queue")
        return self.items[0]
    
    def is_empty(self):
        return len(self.items) == 0
    
    def size(self):
        return len(self.items)
    
    def view(self):
        return f"Queue: {self.items}"

class WaterfallPriorityQueue:
    """Fila de Prioridade usando heap"""
    def __init__(self):
        self.heap = []
    
    def enqueue(self, item, priority=0):
        heapq.heappush(self.heap, (priority, item))
        return self
    
    def dequeue(self):
        if self.is_empty():
            raise IndexError("dequeue from empty priority queue")
        priority, item = heapq.heappop(self.heap)
        return item
    
    def peek(self):
        if self.is_empty():
            raise IndexError("peek from empty priority queue")
        return self.heap[0][1]
    
    def is_empty(self):
        return len(self.heap) == 0
    
    def size(self):
        return len(self.heap)
    
    def view(self):
        return f"PriorityQueue: {[(p, i) for p, i in self.heap]}"

class LinkedListNode:
    """Nó da lista encadeada"""
    def __init__(self, data):
        self.data = data
        self.next = None

class WaterfallLinkedList:
    """Lista Encadeada Simples"""
    def __init__(self):
        self.head = None
        self.size_count = 0
    
    def append(self, data):
        new_node = LinkedListNode(data)
        if not self.head:
            self.head = new_node
        else:
            current = self.head
            while current.next:
                current = current.next
            current.next = new_node
        self.size_count += 1
        return self
    
    def prepend(self, data):
        new_node = LinkedListNode(data)
        new_node.next = self.head
        self.head = new_node
        self.size_count += 1
        return self
    
    def remove(self, data):
        if not self.head:
            return False
        
        if self.head.data == data:
            self.head = self.head.next
            self.size_count -= 1
            return True
        
        current = self.head
        while current.next:
            if current.next.data == data:
                current.next = current.next.next
                self.size_count -= 1
                return True
            current = current.next
        return False
    
    def find(self, data):
        current = self.head
        index = 0
        while current:
            if current.data == data:
                return index
            current = current.next
            index += 1
        return -1
    
    def get(self, index):
        if index < 0 or index >= self.size_count:
            raise IndexError("list index out of range")
        current = self.head
        for _ in range(index):
            current = current.next
        return current.data
    
    def size(self):
        return self.size_count
    
    def is_empty(self):
        return self.head is None
    
    def view(self):
        items = []
        current = self.head
        while current:
            items.append(current.data)
            current = current.next
        return f"LinkedList: {items}"

class DoublyLinkedListNode:
    """Nó da lista duplamente encadeada"""
    def __init__(self, data):
        self.data = data
        self.next = None
        self.prev = None

class WaterfallDoublyLinkedList:
    """Lista Duplamente Encadeada"""
    def __init__(self):
        self.head = None
        self.tail = None
        self.size_count = 0
    
    def append(self, data):
        new_node = DoublyLinkedListNode(data)
        if not self.head:
            self.head = self.tail = new_node
        else:
            new_node.prev = self.tail
            self.tail.next = new_node
            self.tail = new_node
        self.size_count += 1
        return self
    
    def prepend(self, data):
        new_node = DoublyLinkedListNode(data)
        if not self.head:
            self.head = self.tail = new_node
        else:
            new_node.next = self.head
            self.head.prev = new_node
            self.head = new_node
        self.size_count += 1
        return self
    
    def remove(self, data):
        current = self.head
        while current:
            if current.data == data:
                if current.prev:
                    current.prev.next = current.next
                else:
                    self.head = current.next
                
                if current.next:
                    current.next.prev = current.prev
                else:
                    self.tail = current.prev
                
                self.size_count -= 1
                return True
            current = current.next
        return False
    
    def size(self):
        return self.size_count
    
    def view(self):
        items = []
        current = self.head
        while current:
            items.append(current.data)
            current = current.next
        return f"DoublyLinkedList: {items}"

class BinaryTreeNode:
    """Nó da árvore binária"""
    def __init__(self, data):
        self.data = data
        self.left = None
        self.right = None

class WaterfallBinaryTree:
    """Árvore Binária de Busca"""
    def __init__(self):
        self.root = None
    
    def insert(self, data):
        self.root = self._insert_recursive(self.root, data)
        return self
    
    def _insert_recursive(self, node, data):
        if not node:
            return BinaryTreeNode(data)
        
        if data < node.data:
            node.left = self._insert_recursive(node.left, data)
        elif data > node.data:
            node.right = self._insert_recursive(node.right, data)
        
        return node
    
    def search(self, data):
        return self._search_recursive(self.root, data)
    
    def _search_recursive(self, node, data):
        if not node or node.data == data:
            return node is not None
        
        if data < node.data:
            return self._search_recursive(node.left, data)
        return self._search_recursive(node.right, data)
    
    def inorder(self):
        result = []
        self._inorder_recursive(self.root, result)
        return result
    
    def _inorder_recursive(self, node, result):
        if node:
            self._inorder_recursive(node.left, result)
            result.append(node.data)
            self._inorder_recursive(node.right, result)
    
    def view(self):
        return f"BinaryTree (inorder): {self.inorder()}"

class WaterfallGraph:
    """Grafo usando lista de adjacência"""
    def __init__(self, directed=False):
        self.graph = {}
        self.directed = directed
    
    def add_vertex(self, vertex):
        if vertex not in self.graph:
            self.graph[vertex] = []
        return self
    
    def add_edge(self, vertex1, vertex2, weight=1):
        if vertex1 not in self.graph:
            self.add_vertex(vertex1)
        if vertex2 not in self.graph:
            self.add_vertex(vertex2)
        
        self.graph[vertex1].append((vertex2, weight))
        if not self.directed:
            self.graph[vertex2].append((vertex1, weight))
        return self
    
    def get_vertices(self):
        return list(self.graph.keys())
    
    def get_edges(self, vertex):
        return self.graph.get(vertex, [])
    
    def view(self):
        return f"Graph: {dict(self.graph)}"

class WaterfallFile:
    """Manipulação de arquivos"""
    def __init__(self, filename, mode='r'):
        self.filename = filename
        self.mode = mode
        self.file_handle = None
    
    def open(self):
        try:
            self.file_handle = open(self.filename, self.mode)
            return True
        except Exception:
            return False
    
    def close(self):
        if self.file_handle:
            self.file_handle.close()
            self.file_handle = None
        return self
    
    def read(self):
        if not self.file_handle:
            raise ValueError("File not opened")
        return self.file_handle.read()
    
    def write(self, data):
        if not self.file_handle:
            raise ValueError("File not opened")
        self.file_handle.write(str(data))
        return self
    
    def readline(self):
        if not self.file_handle:
            raise ValueError("File not opened")
        return self.file_handle.readline().rstrip('\n')
    
    def exists(self):
        return os.path.exists(self.filename)
    
    def delete(self):
        if os.path.exists(self.filename):
            os.remove(self.filename)
        return self

# Game Development Classes

class WaterfallGameObject:
    """GameObject base para desenvolvimento de jogos"""
    _next_id = 1
    _all_objects = []
    
    def __init__(self, name="GameObject"):
        self.id = WaterfallGameObject._next_id
        WaterfallGameObject._next_id += 1
        self.name = name
        self.active = True
        self.enabled = True
        self.components = {}
        self.transform = {"position": (0, 0, 0), "rotation": (0, 0, 0), "scale": (1, 1, 1)}
        self.children = []
        self.parent = None
        
        # Callbacks do ciclo de vida
        self.awake_callbacks = []
        self.start_callbacks = []
        self.update_callbacks = []
        self.fixed_update_callbacks = []
        self.late_update_callbacks = []
        self.enable_callbacks = []
        self.disable_callbacks = []
        
        WaterfallGameObject._all_objects.append(self)
        self._has_started = False
    
    def set_active(self, active):
        was_active = self.active
        self.active = active
        if active and not was_active:
            self._on_enable()
        elif not active and was_active:
            self._on_disable()
        return self
    
    def set_enabled(self, enabled):
        self.enabled = enabled
        return self
    
    def add_component(self, component_type, component):
        self.components[component_type] = component
        return self
    
    def get_component(self, component_type):
        return self.components.get(component_type)
    
    def add_child(self, child):
        child.parent = self
        self.children.append(child)
        return self
    
    def set_position(self, x, y, z=0):
        self.transform["position"] = (x, y, z)
        return self
    
    def get_position(self):
        return self.transform["position"]
    
    def translate(self, x, y, z=0):
        pos = self.transform["position"]
        self.transform["position"] = (pos[0] + x, pos[1] + y, pos[2] + z)
        return self
    
    def set_rotation(self, x, y, z=0):
        self.transform["rotation"] = (x, y, z)
        return self
    
    def rotate(self, x, y, z=0):
        rot = self.transform["rotation"]
        self.transform["rotation"] = (rot[0] + x, rot[1] + y, rot[2] + z)
        return self
    
    def set_scale(self, x, y, z=1):
        self.transform["scale"] = (x, y, z)
        return self
    
    def destroy(self):
        if self in WaterfallGameObject._all_objects:
            WaterfallGameObject._all_objects.remove(self)
        if self.parent:
            self.parent.children.remove(self)
        return self
    
    def find_child(self, name):
        for child in self.children:
            if child.name == name:
                return child
        return None
    
    def _awake(self):
        for callback in self.awake_callbacks:
            callback()
    
    def _start(self):
        if not self._has_started:
            for callback in self.start_callbacks:
                callback()
            self._has_started = True
    
    def _update(self, delta_time):
        if self.active and self.enabled:
            for callback in self.update_callbacks:
                callback(delta_time)
    
    def _fixed_update(self, fixed_delta_time):
        if self.active and self.enabled:
            for callback in self.fixed_update_callbacks:
                callback(fixed_delta_time)
    
    def _late_update(self, delta_time):
        if self.active and self.enabled:
            for callback in self.late_update_callbacks:
                callback(delta_time)
    
    def _on_enable(self):
        for callback in self.enable_callbacks:
            callback()
    
    def _on_disable(self):
        for callback in self.disable_callbacks:
            callback()
    
    def view(self):
        pos = self.transform["position"]
        return f"GameObject('{self.name}', pos=({pos[0]}, {pos[1]}, {pos[2]}), active={self.active})"
    
    @staticmethod
    def find_by_name(name):
        for obj in WaterfallGameObject._all_objects:
            if obj.name == name:
                return obj
        return None
    
    @staticmethod
    def find_all_by_tag(tag):
        # Implementação básica de tags
        return [obj for obj in WaterfallGameObject._all_objects 
                if obj.components.get("tag") == tag]
    
    @staticmethod
    def get_all_objects():
        return WaterfallGameObject._all_objects.copy()

class WaterfallGameEngine:
    """Motor de jogo simples para executar GameObjects"""
    def __init__(self):
        self.is_running = False
        self.frame_count = 0
        self.time = 0.0
        self.delta_time = 0.016  # 60 FPS
        self.fixed_delta_time = 0.02  # 50 FPS
        self.time_scale = 1.0
    
    def start_engine(self):
        """Inicia o motor do jogo"""
        self.is_running = True
        
        # Chama Awake em todos os objetos
        for obj in WaterfallGameObject._all_objects:
            obj._awake()
        
        # Chama Start em todos os objetos
        for obj in WaterfallGameObject._all_objects:
            obj._start()
        
        print("🎮 Game Engine iniciado!")
        return self
    
    def update_frame(self):
        """Atualiza um frame do jogo"""
        if not self.is_running:
            return
        
        self.frame_count += 1
        self.time += self.delta_time * self.time_scale
        
        # Update em todos os objetos
        for obj in WaterfallGameObject._all_objects:
            obj._update(self.delta_time * self.time_scale)
        
        # Fixed Update (menos frequente)
        if self.frame_count % 3 == 0:  # A cada 3 frames
            for obj in WaterfallGameObject._all_objects:
                obj._fixed_update(self.fixed_delta_time * self.time_scale)
        
        # Late Update
        for obj in WaterfallGameObject._all_objects:
            obj._late_update(self.delta_time * self.time_scale)
    
    def stop_engine(self):
        """Para o motor do jogo"""
        self.is_running = False
        print("🛑 Game Engine parado!")
        return self
    
    def simulate_frames(self, num_frames):
        """Simula múltiplos frames para teste"""
        print(f"🎬 Simulando {num_frames} frames...")
        for _ in range(num_frames):
            self.update_frame()
        # print(f"[OK] Simulação completa! Frame atual: {self.frame_count}")

# Sistema de Criptografia Avançado

class WaterfallCrypto:
    """Sistema de criptografia avançado para Waterfall"""
    
    def __init__(self):
        self.algorithms = ['AES', 'XOR', 'Caesar', 'Base64', 'Hash']
    
    def generate_key(self, algorithm='AES'):
        """Gera uma chave segura para o algoritmo especificado"""
        if algorithm == 'AES':
            return base64.urlsafe_b64encode(secrets.token_bytes(32)).decode()
        elif algorithm == 'XOR':
            return secrets.token_hex(16)
        elif algorithm == 'Caesar':
            return str(secrets.randbelow(25) + 1)  # 1-25
        else:
            return secrets.token_hex(32)
    
    def encrypt(self, data, key, algorithm='AES'):
        """Criptografa dados usando o algoritmo especificado"""
        try:
            if algorithm == 'AES':
                return self._encrypt_aes(str(data), key)
            elif algorithm == 'XOR':
                return self._encrypt_xor(str(data), key)
            elif algorithm == 'Caesar':
                return self._encrypt_caesar(str(data), int(key))
            elif algorithm == 'Base64':
                return base64.b64encode(str(data).encode()).decode()
            else:
                raise ValueError(f"Algoritmo não suportado: {algorithm}")
        except Exception as e:
            raise RuntimeError(f"Erro na criptografia: {str(e)}")
    
    def decrypt(self, encrypted_data, key, algorithm='AES'):
        """Descriptografa dados usando o algoritmo especificado"""
        try:
            if algorithm == 'AES':
                return self._decrypt_aes(encrypted_data, key)
            elif algorithm == 'XOR':
                return self._decrypt_xor(encrypted_data, key)
            elif algorithm == 'Caesar':
                return self._decrypt_caesar(encrypted_data, int(key))
            elif algorithm == 'Base64':
                return base64.b64decode(encrypted_data).decode()
            else:
                raise ValueError(f"Algoritmo não suportado: {algorithm}")
        except Exception as e:
            raise RuntimeError(f"Erro na descriptografia: {str(e)}")
    
    def hash_data(self, data, algorithm='SHA256'):
        """Gera hash dos dados"""
        data_bytes = str(data).encode()
        if algorithm == 'SHA256':
            return hashlib.sha256(data_bytes).hexdigest()
        elif algorithm == 'MD5':
            return hashlib.md5(data_bytes).hexdigest()
        elif algorithm == 'SHA1':
            return hashlib.sha1(data_bytes).hexdigest()
        else:
            raise ValueError(f"Algoritmo de hash não suportado: {algorithm}")
    
    def _encrypt_aes(self, data, key):
        """Criptografia AES simplificada"""
        # Simulação de AES - em produção usaria cryptography.fernet
        key_bytes = key.encode()[:32].ljust(32, b'0')
        result = ""
        for i, char in enumerate(data):
            key_char = key_bytes[i % len(key_bytes)]
            encrypted_char = chr((ord(char) + key_char) % 256)
            result += encrypted_char
        return base64.b64encode(result.encode()).decode()
    
    def _decrypt_aes(self, encrypted_data, key):
        """Descriptografia AES simplificada"""
        try:
            data = base64.b64decode(encrypted_data).decode()
            key_bytes = key.encode()[:32].ljust(32, b'0')
            result = ""
            for i, char in enumerate(data):
                key_char = key_bytes[i % len(key_bytes)]
                decrypted_char = chr((ord(char) - key_char) % 256)
                result += decrypted_char
            return result
        except:
            raise RuntimeError("Dados ou chave inválidos para AES")
    
    def _encrypt_xor(self, data, key):
        """Criptografia XOR"""
        key_bytes = bytes.fromhex(key)
        result = ""
        for i, char in enumerate(data):
            key_byte = key_bytes[i % len(key_bytes)]
            encrypted_byte = ord(char) ^ key_byte
            result += f"{encrypted_byte:02x}"
        return result
    
    def _decrypt_xor(self, encrypted_data, key):
        """Descriptografia XOR"""
        key_bytes = bytes.fromhex(key)
        result = ""
        # Processa em pares de hex
        for i in range(0, len(encrypted_data), 2):
            hex_pair = encrypted_data[i:i+2]
            encrypted_byte = int(hex_pair, 16)
            key_byte = key_bytes[(i//2) % len(key_bytes)]
            decrypted_byte = encrypted_byte ^ key_byte
            result += chr(decrypted_byte)
        return result
    
    def _encrypt_caesar(self, data, shift):
        """Cifra de César"""
        result = ""
        for char in data:
            if char.isalpha():
                ascii_offset = ord('A') if char.isupper() else ord('a')
                shifted = (ord(char) - ascii_offset + shift) % 26
                result += chr(shifted + ascii_offset)
            else:
                result += char
        return result
    
    def _decrypt_caesar(self, encrypted_data, shift):
        """Descriptografia César"""
        return self._encrypt_caesar(encrypted_data, -shift)

class WaterfallSaveSystem:
    """Sistema de save/load simplificado para jogos"""
    
    def __init__(self):
        self.save_directory = "saves"
        self.crypto = WaterfallCrypto()
        self.default_key = None
        self.encrypted = False
        
        # Criar diretório de saves se não existir
        if not os.path.exists(self.save_directory):
            os.makedirs(self.save_directory)
    
    def enable_encryption(self, password=None):
        """Ativa criptografia para os saves"""
        if password:
            self.default_key = self.crypto.hash_data(password)[:32]
        else:
            self.default_key = self.crypto.generate_key()
        self.encrypted = True
        return self.default_key
    
    def disable_encryption(self):
        """Desativa criptografia"""
        self.encrypted = False
        self.default_key = None
        return self
    
    def save_game(self, save_name, game_data, encrypt=None):
        """Salva dados do jogo"""
        try:
            # Converte dados para JSON
            if isinstance(game_data, dict):
                json_data = json.dumps(game_data, indent=2)
            else:
                json_data = json.dumps({"data": game_data}, indent=2)
            
            # Decide se vai criptografar
            should_encrypt = encrypt if encrypt is not None else self.encrypted
            
            if should_encrypt and self.default_key:
                # Criptografa os dados
                encrypted_data = self.crypto.encrypt(json_data, self.default_key, 'AES')
                final_data = {
                    "encrypted": True,
                    "algorithm": "AES",
                    "data": encrypted_data,
                    "timestamp": self.crypto.hash_data(str(hash(json_data)))[:16]
                }
            else:
                # Salva sem criptografia
                final_data = {
                    "encrypted": False,
                    "data": json_data,
                    "timestamp": self.crypto.hash_data(str(hash(json_data)))[:16]
                }
            
            # Salva arquivo
            save_path = os.path.join(self.save_directory, f"{save_name}.wfsave")
            with open(save_path, 'w') as f:
                json.dump(final_data, f, indent=2)
            
            return f"Save '{save_name}' criado com sucesso!"
            
        except Exception as e:
            raise RuntimeError(f"Erro ao salvar: {str(e)}")
    
    def load_game(self, save_name, key=None):
        """Carrega dados do jogo"""
        try:
            save_path = os.path.join(self.save_directory, f"{save_name}.wfsave")
            
            if not os.path.exists(save_path):
                raise FileNotFoundError(f"Save '{save_name}' não encontrado")
            
            # Carrega arquivo
            with open(save_path, 'r') as f:
                save_data = json.load(f)
            
            # Verifica se está criptografado
            if save_data.get("encrypted", False):
                if not key and not self.default_key:
                    raise ValueError("Save criptografado requer chave")
                
                decryption_key = key or self.default_key
                algorithm = save_data.get("algorithm", "AES")
                
                # Descriptografa
                decrypted_data = self.crypto.decrypt(save_data["data"], decryption_key, algorithm)
                game_data = json.loads(decrypted_data)
            else:
                # Dados não criptografados
                if isinstance(save_data["data"], str):
                    game_data = json.loads(save_data["data"])
                else:
                    game_data = save_data["data"]
            
            return game_data
            
        except Exception as e:
            raise RuntimeError(f"Erro ao carregar: {str(e)}")
    
    def list_saves(self):
        """Lista todos os saves disponíveis"""
        saves = []
        if os.path.exists(self.save_directory):
            for filename in os.listdir(self.save_directory):
                if filename.endswith('.wfsave'):
                    save_name = filename[:-7]  # Remove .wfsave
                    saves.append(save_name)
        return saves
    
    def delete_save(self, save_name):
        """Deleta um save"""
        try:
            save_path = os.path.join(self.save_directory, f"{save_name}.wfsave")
            if os.path.exists(save_path):
                os.remove(save_path)
                return f"Save '{save_name}' deletado com sucesso!"
            else:
                raise FileNotFoundError(f"Save '{save_name}' não encontrado")
        except Exception as e:
            raise RuntimeError(f"Erro ao deletar: {str(e)}")
    
    def save_exists(self, save_name):
        """Verifica se um save existe"""
        save_path = os.path.join(self.save_directory, f"{save_name}.wfsave")
        return os.path.exists(save_path)
    
    def get_save_info(self, save_name):
        """Obtém informações sobre um save"""
        try:
            save_path = os.path.join(self.save_directory, f"{save_name}.wfsave")
            
            if not os.path.exists(save_path):
                raise FileNotFoundError(f"Save '{save_name}' não encontrado")
            
            with open(save_path, 'r') as f:
                save_data = json.load(f)
            
            # Retorna como string formatada ao invés de dict
            info_str = f"name:{save_name},encrypted:{save_data.get('encrypted', False)},algorithm:{save_data.get('algorithm', 'None')},timestamp:{save_data.get('timestamp', 'Unknown')},size:{os.path.getsize(save_path)}"
            
            return info_str
            
        except Exception as e:
            raise RuntimeError(f"Erro ao obter informações: {str(e)}")

# Instância global do sistema de save
save_system = WaterfallSaveSystem()

# Instância global do motor do jogo
game_engine = WaterfallGameEngine()
game_engine = WaterfallGameEngine()

class Interpreter:
    def __init__(self):
        self.variables = {"null": None}  # null é uma constante global
        self.variable_types = {}
        self.pointer_variables = {}  # Armazena variáveis ponteiro
        self.constants = {"null": None}  # null também é uma constante
        self.functions = {}
        self.classes = {}            # Para classes definidas pelo usuário
        self.interfaces = {}         # Para interfaces
        self.current_instance = None # Instância atual (para this)
        self.call_stack = []
        
        # Sistema de módulos
        self.module_manager = ModuleManager()
        self.current_module = None  # Módulo atual sendo executado
        self.imported_modules = {}  # Módulos importados no escopo atual
        
        self.setup_builtin_functions()
    
    def setup_builtin_functions(self):
        """Define funções gráficas e outras funções built-in"""
        self.builtin_functions = {
            # Funções gráficas modernas
            'CreateWindow': self.create_window,
            'CloseWindow': self.close_window,
            'RunWindow': self.run_window,
            'RunFrame': self.run_frame,
            'SetFPS': self.set_fps,
            'SetBackgroundColor': self.set_background_color,
            
            # Desenho direto
            'DrawRect': self.draw_rect,
            'DrawCircle': self.draw_circle,
            'DrawLine': self.draw_line,
            'DrawText': self.draw_text,
            
            # Sistema de Sprites
            'CreateSprite': self.create_sprite,
            'AddSprite': self.add_sprite,
            'RemoveSprite': self.remove_sprite,
            'FindSpritesByTag': self.find_sprites_by_tag,
            'ClearSprites': self.clear_sprites,
            
            # Sistema de Som
            'CreateSound': self.create_sound,
            'LoadSound': self.load_sound,
            'PlaySound': self.play_sound,
            'StopSound': self.stop_sound,
            'LoadMusic': self.load_music,
            'PlayMusic': self.play_music,
            'StopMusic': self.stop_music,
            'SetMusicVolume': self.set_music_volume,
            'SetSFXVolume': self.set_sfx_volume,
            
            # Sistema de Input
            'IsKeyPressed': self.is_key_pressed,
            'IsKeyJustPressed': self.is_key_just_pressed,
            'IsMousePressed': self.is_mouse_pressed,
            'IsMouseJustClicked': self.is_mouse_just_clicked,
            'GetMousePosition': self.get_mouse_position,
            
            # Cores
            'RGB': self.rgb_color,
            'GetColor': self.get_color,
            
            # Funções gráficas antigas (compatibilidade)
            'createWindow': self.create_window,
            'closeWindow': self.close_window,
            'runWindow': self.run_window,
            'runFrame': self.run_frame,
            'setFPS': self.set_fps,
            'setBackgroundColor': self.set_background_color,
            'drawRect': self.draw_rect,
            'drawCircle': self.draw_circle,
            'drawLine': self.draw_line,
            'drawText': self.draw_text,
            'clearScreen': self.clear_screen,
            'createSprite': self.create_sprite,
            'addSprite': self.add_sprite,
            'removeSprite': self.remove_sprite,
            'findSpritesByTag': self.find_sprites_by_tag,
            'clearSprites': self.clear_sprites,
            'createSound': self.create_sound,
            'loadSound': self.load_sound,
            'playSound': self.play_sound,
            'stopSound': self.stop_sound,
            'loadMusic': self.load_music,
            'playMusic': self.play_music,
            'stopMusic': self.stop_music,
            'setMusicVolume': self.set_music_volume,
            'setSFXVolume': self.set_sfx_volume,
            'isKeyPressed': self.is_key_pressed,
            'isKeyJustPressed': self.is_key_just_pressed,
            'isMousePressed': self.is_mouse_pressed,
            'isMouseJustClicked': self.is_mouse_just_clicked,
            'getMousePosition': self.get_mouse_position,
            'updateScreen': self.update_screen,
            'criar_janela': self.create_window,
            'desenhar_retangulo': self.create_window,  # Placeholder
            'desenhar_circulo': self.create_window,  # Placeholder
            
            # Funções de string
            'charAt': self.char_at,
            'substring': self.substring,
            'first': self.first_char,
            'last': self.last_char,
            'reverse': self.reverse_string,
            'length': self.string_length,
            
            # Funções matemáticas
            'sqrt': self.sqrt,
            'pow': self.power,
            'abs': self.absolute,
            'round': self.round_num,
            'min': self.minimum,
            'max': self.maximum,
            'random': self.random_num,
            
            # Estruturas de dados nativas
            'Stack': lambda args: WaterfallStack(),
            'Queue': lambda args: WaterfallQueue(),
            'PriorityQueue': lambda args: WaterfallPriorityQueue(),
            'LinkedList': lambda args: WaterfallLinkedList(),
            'DoublyLinkedList': lambda args: WaterfallDoublyLinkedList(),
            'BinaryTree': lambda args: WaterfallBinaryTree(),
            'Graph': lambda args: WaterfallGraph(args[0] if args else False),
            'File': lambda args: WaterfallFile(args[0], args[1] if len(args) > 1 else 'r'),
            
            # Game Development
            'GameObject': lambda args: WaterfallGameObject(args[0] if args else "GameObject"),
            'StartEngine': lambda args: game_engine.start_engine(),
            'StopEngine': lambda args: game_engine.stop_engine(),
            'UpdateFrame': lambda args: game_engine.update_frame(),
            'SimulateFrames': lambda args: game_engine.simulate_frames(args[0] if args else 1),
            'GetFrameCount': lambda args: game_engine.get_frame_count(),
            'GetTime': lambda args: game_engine.get_time(),
            'SetTimeScale': lambda args: game_engine.set_time_scale(args[0] if args else 1.0),
            'FindGameObject': lambda args: WaterfallGameObject.find_by_name(args[0]),
            'GetAllGameObjects': lambda args: WaterfallGameObject.get_all_objects(),
            'range': lambda args: list(range(args[0], args[1] if len(args) > 1 else 0, args[2] if len(args) > 2 else 1)) if args else [],
            
            # Sistema de Criptografia
            'Crypto': lambda args: WaterfallCrypto(),
            'GenerateKey': lambda args: WaterfallCrypto().generate_key(args[0] if args else 'AES'),
            'Encrypt': lambda args: WaterfallCrypto().encrypt(args[0], args[1], args[2] if len(args) > 2 else 'AES') if len(args) >= 2 else None,
            'Decrypt': lambda args: WaterfallCrypto().decrypt(args[0], args[1], args[2] if len(args) > 2 else 'AES') if len(args) >= 2 else None,
            'Hash': lambda args: WaterfallCrypto().hash_data(args[0], args[1] if len(args) > 1 else 'SHA256') if args else None,
            
            # Sistema de Save
            'SaveSystem': lambda args: save_system,
            'SaveGame': lambda args: save_system.save_game(args[0], args[1], args[2] if len(args) > 2 else None) if len(args) >= 2 else None,
            'LoadGame': lambda args: save_system.load_game(args[0], args[1] if len(args) > 1 else None) if args else None,
            'ListSaves': lambda args: save_system.list_saves(),
            'DeleteSave': lambda args: save_system.delete_save(args[0]) if args else None,
            'SaveExists': lambda args: save_system.save_exists(args[0]) if args else None,
            'GetSaveInfo': lambda args: save_system.get_save_info(args[0]) if args else None,
            'EnableEncryption': lambda args: save_system.enable_encryption(args[0] if args else None),
            'DisableEncryption': lambda args: save_system.disable_encryption(),
            
            # Higher-Order Functions
            'map': self.map_func,
            'filter': self.filter_func,
            'reduce': self.reduce_func,
            'forEach': self.foreach_func,
            'find': self.find_func,
            'findIndex': self.find_index_func,
            'some': self.some_func,
            'every': self.every_func,
            
            # JSON Support
            'parseJSON': self.parse_json,
            'toJSON': self.to_json,
            'prettyJSON': self.pretty_json,
            
            # Enhanced File I/O
            'readFile': self.read_file,
            'writeFile': self.write_file,
            'appendFile': self.append_file,
            'fileExists': self.file_exists,
            'deleteFile': self.delete_file,
            'listFiles': self.list_files,
            
            # Array Methods
            'push': self.array_push,
            'pop': self.array_pop,
            'shift': self.array_shift,
            'unshift': self.array_unshift,
            'slice': self.array_slice,
            'indexOf': self.array_index_of,
            'includes': self.array_includes,
            'join': self.array_join,
            'concat': self.array_concat,
            'reverse': self.array_reverse,
            'sort': self.array_sort,
            
            # String Methods
            'startsWith': self.string_starts_with,
            'endsWith': self.string_ends_with,
            'strIncludes': self.string_includes,
            'replace': self.string_replace,
            'split': self.string_split,
            'trim': self.string_trim,
            'upper': self.string_upper,
            'lower': self.string_lower,
            'substring': self.string_substring,
            'charAt': self.string_char_at,
            'repeat': self.string_repeat,
            
            # Outras funções
            'print': self.print_func,
            'str': lambda args: str(args[0]) if args else "",
            'int': lambda args: int(float(args[0])) if args else 0,
            'float': lambda args: float(args[0]) if args else 0.0,
            'bool': lambda args: bool(args[0]) if args else False,
            'len': lambda args: len(args[0]) if args else 0,
            'type': lambda args: type(args[0]).__name__ if args else "none",
        }
    
    # === SISTEMA GRÁFICO MODERNO ===
    
    def create_window(self, args):
        """Criar janela real com Pygame"""
        if not GRAPHICS_AVAILABLE:
            print("❌ Sistema gráfico não disponível. Instale pygame: pip install pygame")
            return None
            
        width = args[0] if len(args) > 0 else 800
        height = args[1] if len(args) > 1 else 600
        title = args[2] if len(args) > 2 else "Waterfall Game"
        
        window = WaterfallWindow(width, height, title)
        if window.create():
            set_current_window(window)
            # print(f"[Window] Janela criada: {width}x{height} - {title}")
            return window
        else:
            print("❌ Falha ao criar janela")
            return None
    
    def close_window(self, args):
        """Fechar janela atual"""
        window = get_current_window()
        if window:
            window.close()
            set_current_window(None)
            print("🚪 Janela fechada")
        return None
    
    def run_window(self, args):
        """Executar loop principal da janela"""
        window = get_current_window()
        if window:
            print("🎮 Iniciando loop da janela...")
            window.run()
        else:
            print("❌ Nenhuma janela ativa")
        return None
    
    def run_frame(self, args):
        """Executar um frame da janela"""
        window = get_current_window()
        if window:
            return window.run_frame()
        return False
    
    def set_fps(self, args):
        """Definir FPS da janela"""
        window = get_current_window()
        if window and args:
            fps = args[0]
            window.set_fps(fps)
            # print(f"[FPS] FPS definido para: {fps}")
        return None
    
    def set_background_color(self, args):
        """Definir cor de fundo"""
        window = get_current_window()
        if window and args:
            color = args[0]
            window.set_background_color(color)
            # print(f"[Color] Cor de fundo: {color}")
        return None
    
    def clear_screen(self, args):
        """Limpar a tela da janela"""
        window = get_current_window()
        if window and window.screen:
            # Preenche com a cor de fundo atual
            window.screen.fill(window.background_color)
        return None
    
    def update_screen(self, args):
        """Atualizar a tela da janela"""
        window = get_current_window()
        if window:
            import pygame
            pygame.display.flip()
        return None
    
    def draw_rect(self, args):
        """Desenhar retângulo na janela"""
        window = get_current_window()
        if window and len(args) >= 4:
            x, y, width, height = args[0], args[1], args[2], args[3]
            color = args[4] if len(args) > 4 else "white"
            window.draw_rect(x, y, width, height, color)
        return None
    
    def draw_circle(self, args):
        """Desenhar círculo na janela"""
        window = get_current_window()
        if window and len(args) >= 3:
            x, y, radius = args[0], args[1], args[2]
            color = args[3] if len(args) > 3 else "white"
            window.draw_circle(x, y, radius, color)
        return None
    
    def draw_line(self, args):
        """Desenhar linha na janela"""
        window = get_current_window()
        if window and len(args) >= 4:
            x1, y1, x2, y2 = args[0], args[1], args[2], args[3]
            color = args[4] if len(args) > 4 else "white"
            width = args[5] if len(args) > 5 else 1
            window.draw_line(x1, y1, x2, y2, color, width)
        return None
    
    def draw_text(self, args):
        """Desenhar texto na janela"""
        window = get_current_window()
        if window and len(args) >= 3:
            text, x, y = args[0], args[1], args[2]
            size = args[3] if len(args) > 3 else 24
            color = args[4] if len(args) > 4 else "white"
            window.draw_text(text, x, y, size, color)
        return None
    
    # === SISTEMA DE SPRITES ===
    
    def create_sprite(self, args):
        """Criar novo sprite"""
        x = args[0] if len(args) > 0 else 0
        y = args[1] if len(args) > 1 else 0
        width = args[2] if len(args) > 2 else 32
        height = args[3] if len(args) > 3 else 32
        
        sprite = WaterfallSprite(x, y, width, height)
        # print(f"[Game] Sprite criado: pos({x},{y}) size({width},{height})")
        return sprite
    
    def add_sprite(self, args):
        """Adicionar sprite à cena"""
        window = get_current_window()
        if window and args:
            sprite = args[0]
            if isinstance(sprite, WaterfallSprite):
                window.add_sprite(sprite)
                print("➕ Sprite adicionado à cena")
        return None
    
    def remove_sprite(self, args):
        """Remover sprite da cena"""
        window = get_current_window()
        if window and args:
            sprite = args[0]
            if isinstance(sprite, WaterfallSprite):
                window.remove_sprite(sprite)
                print("➖ Sprite removido da cena")
        return None
    
    def find_sprites_by_tag(self, args):
        """Encontrar sprites por tag"""
        window = get_current_window()
        if window and args:
            tag = args[0]
            return window.find_sprites_by_tag(tag)
        return []
    
    def clear_sprites(self, args):
        """Limpar todos os sprites"""
        window = get_current_window()
        if window:
            window.clear_sprites()
            print("🧹 Todos os sprites removidos")
        return None
    
    # === SISTEMA DE SOM ===
    
    def create_sound(self, args):
        """Criar sistema de som"""
        return WaterfallSound()
    
    def load_sound(self, args):
        """Carregar efeito sonoro"""
        window = get_current_window()
        if window and len(args) >= 2:
            name, file_path = args[0], args[1]
            return window.sound_system.load_sound(name, file_path)
        return False
    
    def play_sound(self, args):
        """Reproduzir efeito sonoro"""
        window = get_current_window()
        if window and args:
            name = args[0]
            loops = args[1] if len(args) > 1 else 0
            return window.sound_system.play_sound(name, loops)
        return False
    
    def stop_sound(self, args):
        """Parar efeito sonoro"""
        window = get_current_window()
        if window and args:
            name = args[0]
            window.sound_system.stop_sound(name)
        return None
    
    def load_music(self, args):
        """Carregar música de fundo"""
        window = get_current_window()
        if window and args:
            file_path = args[0]
            return window.sound_system.load_music(file_path)
        return False
    
    def play_music(self, args):
        """Reproduzir música de fundo"""
        window = get_current_window()
        if window:
            loops = args[0] if args else -1
            window.sound_system.play_music(loops)
        return None
    
    def stop_music(self, args):
        """Parar música de fundo"""
        window = get_current_window()
        if window:
            window.sound_system.stop_music()
        return None
    
    def set_music_volume(self, args):
        """Definir volume da música"""
        window = get_current_window()
        if window and args:
            volume = args[0]
            window.sound_system.set_music_volume(volume)
        return None
    
    def set_sfx_volume(self, args):
        """Definir volume dos efeitos sonoros"""
        window = get_current_window()
        if window and args:
            volume = args[0]
            window.sound_system.set_sfx_volume(volume)
        return None
    
    # === SISTEMA DE INPUT ===
    
    def is_key_pressed(self, args):
        """Verificar se tecla está pressionada"""
        window = get_current_window()
        if window and args:
            key = args[0]
            return window.input_system.is_key_pressed(key)
        return False
    
    def is_key_just_pressed(self, args):
        """Verificar se tecla foi pressionada neste frame"""
        window = get_current_window()
        if window and args:
            key = args[0]
            return window.input_system.is_key_just_pressed(key)
        return False
    
    def is_mouse_pressed(self, args):
        """Verificar se botão do mouse está pressionado"""
        window = get_current_window()
        if window:
            button = args[0] if args else 0
            return window.input_system.is_mouse_pressed(button)
        return False
    
    def is_mouse_just_clicked(self, args):
        """Verificar se botão do mouse foi clicado"""
        window = get_current_window()
        if window:
            button = args[0] if args else 0
            return window.input_system.is_mouse_just_clicked(button)
        return False
    
    def get_mouse_position(self, args):
        """Obter posição do mouse"""
        window = get_current_window()
        if window:
            x, y = window.input_system.get_mouse_position()
            return [x, y]  # Retorna como array
        return [0, 0]
    
    # === SISTEMA DE CORES ===
    
    def rgb_color(self, args):
        """Criar cor RGB"""
        if len(args) >= 3:
            r, g, b = args[0], args[1], args[2]
            return WaterfallColor.rgb(r, g, b)
        return WaterfallColor.WHITE
    
    def get_color(self, args):
        """Obter cor por nome"""
        if args:
            color_name = args[0]
            return WaterfallColor.from_name(color_name)
        return WaterfallColor.WHITE
        print("🧹 Tela limpa")
        return None
    
    def print_func(self, args):
        """Função print"""
        values = []
        for arg in args:
            value_str = str(arg)
            # Interpreta escape sequences comuns
            value_str = value_str.replace('\\n', '\n')
            value_str = value_str.replace('\\t', '\t')
            value_str = value_str.replace('\\r', '\r')
            values.append(value_str)
        print(" ".join(values))
        return None
    
    # === FUNÇÕES DE STRING ===
    def char_at(self, args):
        """Retorna caractere em posição específica"""
        if len(args) < 2:
            raise ValueError("charAt requer string e índice")
        string_val = str(args[0])
        index = int(args[1])
        if 0 <= index < len(string_val):
            return string_val[index]
        return ""
    
    def substring(self, args):
        """Retorna substring de start até end"""
        if len(args) < 3:
            raise ValueError("substring requer string, start e end")
        string_val = str(args[0])
        start = int(args[1])
        end = int(args[2])
        return string_val[start:end]
    
    def first_char(self, args):
        """Retorna primeiro caractere"""
        if len(args) < 1:
            raise ValueError("first requer string")
        string_val = str(args[0])
        return string_val[0] if string_val else ""
    
    def last_char(self, args):
        """Retorna último caractere"""
        if len(args) < 1:
            raise ValueError("last requer string")
        string_val = str(args[0])
        return string_val[-1] if string_val else ""
    
    def reverse_string(self, args):
        """Retorna string invertida"""
        if len(args) < 1:
            raise ValueError("reverse requer string")
        string_val = str(args[0])
        return string_val[::-1]
    
    def string_length(self, args):
        """Retorna tamanho da string"""
        if len(args) < 1:
            raise ValueError("length requer string")
        string_val = str(args[0])
        return len(string_val)
    
    # === FUNÇÕES MATEMÁTICAS ===
    def sqrt(self, args):
        """Raiz quadrada"""
        if len(args) < 1:
            raise ValueError("sqrt requer número")
        import math
        return math.sqrt(float(args[0]))
    
    def power(self, args):
        """Potência"""
        if len(args) < 2:
            raise ValueError("pow requer base e expoente")
        return float(args[0]) ** float(args[1])
    
    def absolute(self, args):
        """Valor absoluto"""
        if len(args) < 1:
            raise ValueError("abs requer número")
        return abs(float(args[0]))
    
    def round_num(self, args):
        """Arredondamento"""
        if len(args) < 1:
            raise ValueError("round requer número")
        return round(float(args[0]))
    
    def minimum(self, args):
        """Valor mínimo"""
        if len(args) < 2:
            raise ValueError("min requer pelo menos 2 números")
        return min(float(arg) for arg in args)
    
    def maximum(self, args):
        """Valor máximo"""
        if len(args) < 2:
            raise ValueError("max requer pelo menos 2 números")
        return max(float(arg) for arg in args)
    
    def random_num(self, args):
        """Número aleatório entre 0 e 1, ou entre min e max"""
        import random
        if len(args) == 0:
            return random.random()
        elif len(args) == 2:
            min_val = float(args[0])
            max_val = float(args[1])
            return random.uniform(min_val, max_val)
        else:
            raise ValueError("random aceita 0 ou 2 argumentos")
    
    # === HIGHER-ORDER FUNCTIONS ===
    
    def map_func(self, args):
        """map(collection, func) - Mapeia função sobre coleção"""
        if len(args) < 2:
            raise ValueError("map requer coleção e função")
        
        collection = args[0]
        func = args[1]
        
        result = []
        for item in collection:
            if isinstance(func, WaterfallLambda):
                result.append(func.call([item]))
            elif callable(func):
                result.append(func([item]))
            else:
                raise TypeError("Segundo argumento deve ser função")
        
        return result
    
    def filter_func(self, args):
        """filter(collection, func) - Filtra elementos"""
        if len(args) < 2:
            raise ValueError("filter requer coleção e função")
        
        collection = args[0]
        func = args[1]
        
        result = []
        for item in collection:
            if isinstance(func, WaterfallLambda):
                if func.call([item]):
                    result.append(item)
            elif callable(func):
                if func([item]):
                    result.append(item)
            else:
                raise TypeError("Segundo argumento deve ser função")
        
        return result
    
    def reduce_func(self, args):
        """reduce(collection, func, initial) - Reduz a valor único"""
        if len(args) < 2:
            raise ValueError("reduce requer coleção, função e valor inicial opcional")
        
        collection = args[0]
        func = args[1]
        initial = args[2] if len(args) > 2 else None
        
        if not collection:
            return initial
        
        if initial is not None:
            accumulator = initial
            start_index = 0
        else:
            accumulator = collection[0]
            start_index = 1
        
        for i in range(start_index, len(collection)):
            if isinstance(func, WaterfallLambda):
                accumulator = func.call([accumulator, collection[i]])
            elif callable(func):
                accumulator = func([accumulator, collection[i]])
            else:
                raise TypeError("Segundo argumento deve ser função")
        
        return accumulator
    
    def foreach_func(self, args):
        """forEach(collection, func) - Itera com efeitos colaterais"""
        if len(args) < 2:
            raise ValueError("forEach requer coleção e função")
        
        collection = args[0]
        func = args[1]
        
        for item in collection:
            if isinstance(func, WaterfallLambda):
                func.call([item])
            elif callable(func):
                func([item])
            else:
                raise TypeError("Segundo argumento deve ser função")
        
        return None
    
    def find_func(self, args):
        """find(collection, func) - Encontra primeiro elemento"""
        if len(args) < 2:
            raise ValueError("find requer coleção e função")
        
        collection = args[0]
        func = args[1]
        
        for item in collection:
            if isinstance(func, WaterfallLambda):
                if func.call([item]):
                    return item
            elif callable(func):
                if func([item]):
                    return item
            else:
                raise TypeError("Segundo argumento deve ser função")
        
        return None
    
    def find_index_func(self, args):
        """findIndex(collection, func) - Encontra índice do primeiro elemento"""
        if len(args) < 2:
            raise ValueError("findIndex requer coleção e função")
        
        collection = args[0]
        func = args[1]
        
        for i, item in enumerate(collection):
            if isinstance(func, WaterfallLambda):
                if func.call([item]):
                    return i
            elif callable(func):
                if func([item]):
                    return i
            else:
                raise TypeError("Segundo argumento deve ser função")
        
        return -1
    
    def some_func(self, args):
        """some(collection, func) - Verifica se algum satisfaz"""
        if len(args) < 2:
            raise ValueError("some requer coleção e função")
        
        collection = args[0]
        func = args[1]
        
        for item in collection:
            if isinstance(func, WaterfallLambda):
                if func.call([item]):
                    return True
            elif callable(func):
                if func([item]):
                    return True
            else:
                raise TypeError("Segundo argumento deve ser função")
        
        return False
    
    def every_func(self, args):
        """every(collection, func) - Verifica se todos satisfazem"""
        if len(args) < 2:
            raise ValueError("every requer coleção e função")
        
        collection = args[0]
        func = args[1]
        
        for item in collection:
            if isinstance(func, WaterfallLambda):
                if not func.call([item]):
                    return False
            elif callable(func):
                if not func([item]):
                    return False
            else:
                raise TypeError("Segundo argumento deve ser função")
        
        return True
    
    # === JSON SUPPORT ===
    
    def parse_json(self, args):
        """parseJSON(str) - Parse JSON string"""
        import json
        if len(args) < 1:
            raise ValueError("parseJSON requer string JSON")
        
        try:
            return json.loads(str(args[0]))
        except json.JSONDecodeError as e:
            raise ValueError(f"JSON inválido: {e}")
    
    def to_json(self, args):
        """toJSON(obj) - Serializa para JSON"""
        import json
        if len(args) < 1:
            raise ValueError("toJSON requer objeto")
        
        try:
            return json.dumps(args[0])
        except (TypeError, ValueError) as e:
            raise ValueError(f"Objeto não serializável: {e}")
    
    def pretty_json(self, args):
        """prettyJSON(obj) - JSON formatado"""
        import json
        if len(args) < 1:
            raise ValueError("prettyJSON requer objeto")
        
        try:
            return json.dumps(args[0], indent=2, ensure_ascii=False)
        except (TypeError, ValueError) as e:
            raise ValueError(f"Objeto não serializável: {e}")
    
    # === ENHANCED FILE I/O ===
    
    def read_file(self, args):
        """readFile(path) - Lê arquivo completo"""
        if len(args) < 1:
            raise ValueError("readFile requer caminho do arquivo")
        
        try:
            with open(args[0], 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            raise FileNotFoundError(f"Arquivo não encontrado: {args[0]}")
        except Exception as e:
            raise RuntimeError(f"Erro ao ler arquivo: {e}")
    
    def write_file(self, args):
        """writeFile(path, content) - Escreve arquivo"""
        if len(args) < 2:
            raise ValueError("writeFile requer caminho e conteúdo")
        
        try:
            with open(args[0], 'w', encoding='utf-8') as f:
                f.write(str(args[1]))
            return True
        except Exception as e:
            raise RuntimeError(f"Erro ao escrever arquivo: {e}")
    
    def append_file(self, args):
        """appendFile(path, content) - Adiciona a arquivo"""
        if len(args) < 2:
            raise ValueError("appendFile requer caminho e conteúdo")
        
        try:
            with open(args[0], 'a', encoding='utf-8') as f:
                f.write(str(args[1]))
            return True
        except Exception as e:
            raise RuntimeError(f"Erro ao adicionar a arquivo: {e}")
    
    def file_exists(self, args):
        """fileExists(path) - Verifica se arquivo existe"""
        import os
        if len(args) < 1:
            raise ValueError("fileExists requer caminho do arquivo")
        
        return os.path.exists(args[0])
    
    def delete_file(self, args):
        """deleteFile(path) - Deleta arquivo"""
        import os
        if len(args) < 1:
            raise ValueError("deleteFile requer caminho do arquivo")
        
        try:
            os.remove(args[0])
            return True
        except FileNotFoundError:
            raise FileNotFoundError(f"Arquivo não encontrado: {args[0]}")
        except Exception as e:
            raise RuntimeError(f"Erro ao deletar arquivo: {e}")
    
    def list_files(self, args):
        """listFiles(directory) - Lista arquivos em diretório"""
        import os
        directory = args[0] if args else '.'
        
        try:
            return os.listdir(directory)
        except FileNotFoundError:
            raise FileNotFoundError(f"Diretório não encontrado: {directory}")
        except Exception as e:
            raise RuntimeError(f"Erro ao listar arquivos: {e}")
    
    # === ARRAY METHODS ===
    
    def array_push(self, args):
        """push(array, ...elements) - Adiciona elementos ao final"""
        if len(args) < 2:
            raise ValueError("push requer array e elementos")
        
        arr = args[0]
        if not isinstance(arr, list):
            raise TypeError("Primeiro argumento deve ser array")
        
        for i in range(1, len(args)):
            arr.append(args[i])
        
        return len(arr)
    
    def array_pop(self, args):
        """pop(array) - Remove e retorna último elemento"""
        if len(args) < 1:
            raise ValueError("pop requer array")
        
        arr = args[0]
        if not isinstance(arr, list):
            raise TypeError("Argumento deve ser array")
        
        if not arr:
            return None
        
        return arr.pop()
    
    def array_shift(self, args):
        """shift(array) - Remove e retorna primeiro elemento"""
        if len(args) < 1:
            raise ValueError("shift requer array")
        
        arr = args[0]
        if not isinstance(arr, list):
            raise TypeError("Argumento deve ser array")
        
        if not arr:
            return None
        
        return arr.pop(0)
    
    def array_unshift(self, args):
        """unshift(array, ...elements) - Adiciona elementos ao início"""
        if len(args) < 2:
            raise ValueError("unshift requer array e elementos")
        
        arr = args[0]
        if not isinstance(arr, list):
            raise TypeError("Primeiro argumento deve ser array")
        
        for i in range(len(args) - 1, 0, -1):
            arr.insert(0, args[i])
        
        return len(arr)
    
    def array_slice(self, args):
        """slice(array, start, end) - Retorna subarray"""
        if len(args) < 1:
            raise ValueError("slice requer array")
        
        arr = args[0]
        if not isinstance(arr, list):
            raise TypeError("Primeiro argumento deve ser array")
        
        start = args[1] if len(args) > 1 else 0
        end = args[2] if len(args) > 2 else len(arr)
        
        return arr[start:end]
    
    def array_index_of(self, args):
        """indexOf(array, element) - Retorna índice do elemento"""
        if len(args) < 2:
            raise ValueError("indexOf requer array e elemento")
        
        arr = args[0]
        if not isinstance(arr, list):
            raise TypeError("Primeiro argumento deve ser array")
        
        try:
            return arr.index(args[1])
        except ValueError:
            return -1
    
    def array_includes(self, args):
        """includes(array, element) - Verifica se contém elemento"""
        if len(args) < 2:
            raise ValueError("includes requer array e elemento")
        
        arr = args[0]
        if not isinstance(arr, list):
            raise TypeError("Primeiro argumento deve ser array")
        
        return args[1] in arr
    
    def array_join(self, args):
        """join(array, separator) - Une elementos em string"""
        if len(args) < 1:
            raise ValueError("join requer array")
        
        arr = args[0]
        if not isinstance(arr, list):
            raise TypeError("Primeiro argumento deve ser array")
        
        separator = args[1] if len(args) > 1 else ","
        return str(separator).join(str(x) for x in arr)
    
    def array_concat(self, args):
        """concat(array1, array2, ...) - Concatena arrays"""
        if len(args) < 2:
            raise ValueError("concat requer pelo menos 2 arrays")
        
        result = []
        for arr in args:
            if isinstance(arr, list):
                result.extend(arr)
            else:
                result.append(arr)
        
        return result
    
    def array_reverse(self, args):
        """reverse(array) - Inverte array"""
        if len(args) < 1:
            raise ValueError("reverse requer array")
        
        arr = args[0]
        if not isinstance(arr, list):
            raise TypeError("Argumento deve ser array")
        
        arr.reverse()
        return arr
    
    def array_sort(self, args):
        """sort(array, compareFunc) - Ordena array"""
        if len(args) < 1:
            raise ValueError("sort requer array")
        
        arr = args[0]
        if not isinstance(arr, list):
            raise TypeError("Primeiro argumento deve ser array")
        
        if len(args) > 1 and args[1] is not None:
            # Custom compare function
            func = args[1]
            if isinstance(func, WaterfallLambda):
                arr.sort(key=lambda x: func.call([x]))
            elif callable(func):
                arr.sort(key=lambda x: func([x]))
        else:
            arr.sort()
        
        return arr
    
    # === STRING METHODS ===
    
    def string_starts_with(self, args):
        """startsWith(string, prefix) - Verifica se começa com prefix"""
        if len(args) < 2:
            raise ValueError("startsWith requer string e prefix")
        
        return str(args[0]).startswith(str(args[1]))
    
    def string_ends_with(self, args):
        """endsWith(string, suffix) - Verifica se termina com suffix"""
        if len(args) < 2:
            raise ValueError("endsWith requer string e suffix")
        
        return str(args[0]).endswith(str(args[1]))
    
    def string_includes(self, args):
        """strIncludes(string, substring) - Verifica se contém substring"""
        if len(args) < 2:
            raise ValueError("strIncludes requer string e substring")
        
        return str(args[1]) in str(args[0])
    
    def string_replace(self, args):
        """replace(string, old, new) - Substitui ocorrências"""
        if len(args) < 3:
            raise ValueError("replace requer string, old e new")
        
        return str(args[0]).replace(str(args[1]), str(args[2]))
    
    def string_split(self, args):
        """split(string, separator) - Divide string em array"""
        if len(args) < 1:
            raise ValueError("split requer string")
        
        separator = args[1] if len(args) > 1 else " "
        return str(args[0]).split(str(separator))
    
    def string_trim(self, args):
        """trim(string) - Remove espaços das extremidades"""
        if len(args) < 1:
            raise ValueError("trim requer string")
        
        return str(args[0]).strip()
    
    def string_upper(self, args):
        """upper(string) - Converte para maiúsculas"""
        if len(args) < 1:
            raise ValueError("upper requer string")
        
        return str(args[0]).upper()
    
    def string_lower(self, args):
        """lower(string) - Converte para minúsculas"""
        if len(args) < 1:
            raise ValueError("lower requer string")
        
        return str(args[0]).lower()
    
    def string_substring(self, args):
        """substring(string, start, end) - Extrai substring"""
        if len(args) < 1:
            raise ValueError("substring requer string")
        
        s = str(args[0])
        start = args[1] if len(args) > 1 else 0
        end = args[2] if len(args) > 2 else len(s)
        
        return s[start:end]
    
    def string_char_at(self, args):
        """charAt(string, index) - Retorna caractere no índice"""
        if len(args) < 2:
            raise ValueError("charAt requer string e índice")
        
        s = str(args[0])
        index = args[1]
        
        if 0 <= index < len(s):
            return s[index]
        
        return ""
    
    def string_repeat(self, args):
        """repeat(string, count) - Repete string n vezes"""
        if len(args) < 2:
            raise ValueError("repeat requer string e count")
        
        return str(args[0]) * int(args[1])
    
    # === INTERPRETER CORE ===
    
    def interpret(self, ast):
        for node in ast:
            self.visit(node)
    
    def visit(self, node):
        if isinstance(node, Assignment):
            value = self.visit(node.value)
            
            # Verifica se é assignment em array/dict access
            if isinstance(node.name, ArrayAccess):
                # node.name é um ArrayAccess, ex: arr[0] = valor
                array_var = self.visit(node.name.array)  # Pega a variável array/dict
                index = self.visit(node.name.index)      # Pega o índice
                
                if isinstance(array_var, dict):
                    array_var[index] = value
                elif isinstance(array_var, list):
                    if isinstance(index, int) and 0 <= index < len(array_var):
                        array_var[index] = value
                    else:
                        raise IndexError(f"Índice {index} fora do range")
                else:
                    raise TypeError("Apenas listas e dicionários suportam acesso por índice")
            
            # Verifica se é assignment de propriedade de objeto
            elif isinstance(node.name, PropertyAccess):
                obj = self.visit(node.name.object_expr)
                if isinstance(obj, WaterfallObject):
                    obj.set_property(node.name.property_name, value)
                else:
                    raise TypeError(f"Tipo {type(obj)} não possui propriedades")
            
            else:
                # Assignment normal de variável ou propriedade estática
                
                # Verifica se é assignment de propriedade estática (ClassName.property)
                if isinstance(node.name, str) and "." in node.name:
                    class_name, property_name = node.name.split(".", 1)
                    if class_name in self.classes:
                        class_def = self.classes[class_name]
                        if property_name in class_def.properties:
                            prop_def = class_def.properties[property_name]
                            if prop_def.is_static:
                                class_def.static_properties[property_name] = value
                                return
                            else:
                                raise RuntimeError(f"Propriedade '{property_name}' não é estática")
                        else:
                            raise RuntimeError(f"Propriedade '{property_name}' não encontrada na classe '{class_name}'")
                    else:
                        raise RuntimeError(f"Classe '{class_name}' não encontrada")
                
                # Assignment normal de variável
                # Aplica conversão de tipo se especificado
                if node.var_type:
                    value = self.convert_type(value, node.var_type)
                    self.variable_types[node.name] = node.var_type
                
                self.variables[node.name] = value
        
        elif isinstance(node, PointerAssignment):
            # Cria uma variável ponteiro que sempre avalia a expressão
            pointer_var = PointerVariable(node.expression, self)
            self.pointer_variables[node.name] = pointer_var
            
            if node.var_type:
                self.variable_types[node.name] = node.var_type
        
        elif isinstance(node, ConstantDeclaration):
            # Declara uma constante (valor imutável)
            value = self.visit(node.value)
            
            if node.var_type:
                value = self.convert_type(value, node.var_type)
                self.variable_types[node.name] = node.var_type
            
            self.constants[node.name] = value
        
        elif isinstance(node, SwitchStatement):
            # Executa switch/case
            switch_value = self.visit(node.expression)
            executed = False
            fall_through = False
            
            for case in node.cases:
                case_value = self.visit(case.value)
                
                if switch_value == case_value or fall_through:
                    executed = True
                    fall_through = True
                    
                    try:
                        for stmt in case.statements:
                            self.visit(stmt)
                    except BreakException:
                        fall_through = False
                        break
            
            # Se nenhum case foi executado, executa default
            if not executed and node.default_case:
                for stmt in node.default_case:
                    self.visit(stmt)
        
        elif isinstance(node, IfStatement):
            condition = self.visit(node.condition)
            if condition:
                self.visit(node.then_body)
            elif node.else_body:
                self.visit(node.else_body)
        
        elif isinstance(node, WhileLoop):
            while self.visit(node.condition):
                try:
                    self.visit(node.body)
                except BreakException:
                    break
                except ContinueException:
                    continue
        
        elif isinstance(node, ForLoop):
            # Executa inicialização
            self.visit(node.init)
            # Loop enquanto condição for verdadeira
            while self.visit(node.condition):
                try:
                    self.visit(node.body)
                except BreakException:
                    break
                except ContinueException:
                    pass
                finally:
                    # Sempre executa incremento, exceto se houve break
                    try:
                        self.visit(node.increment)
                    except BreakException:
                        break
        
        elif isinstance(node, ForEachLoop):
            # Obtém o iterável
            iterable = self.visit(node.iterable)
            
            # Verifica se é um iterável válido
            if hasattr(iterable, '__iter__') or isinstance(iterable, (str, list, dict, tuple)):
                try:
                    # Para cada item no iterável
                    for item in iterable:
                        # Define a variável do loop
                        self.variables[node.variable] = item
                        try:
                            self.visit(node.body)
                        except BreakException:
                            break
                        except ContinueException:
                            continue
                except TypeError:
                    raise RuntimeError(f"Objeto '{type(iterable).__name__}' não é iterável")
            else:
                raise RuntimeError(f"Objeto '{type(iterable).__name__}' não é iterável")
        
        elif isinstance(node, BreakStatement):
            raise BreakException()
        
        elif isinstance(node, ContinueStatement):
            raise ContinueException()
        
        elif isinstance(node, FunctionDef):
            self.functions[node.name] = node
        
        elif isinstance(node, FunctionCall):
            # Verifica se é método estático (ClassName.methodName)
            if "." in node.name:
                class_name, method_name = node.name.split(".", 1)
                if class_name in self.classes:
                    class_def = self.classes[class_name]
                    if method_name in class_def.methods:
                        method_def = class_def.methods[method_name]
                        if method_def.is_static:
                            args = [self.visit(arg) for arg in node.args]
                            
                            # Executar método estático
                            old_vars = self.variables.copy()
                            try:
                                for param, arg in zip(method_def.params, args):
                                    self.variables[param] = arg
                                
                                if method_def.body:
                                    self.visit(method_def.body)
                            except ReturnException as e:
                                return e.value
                            finally:
                                self.variables = old_vars
                            return None
                        else:
                            raise RuntimeError(f"Método '{method_name}' não é estático")
                    else:
                        raise RuntimeError(f"Método '{method_name}' não encontrado na classe '{class_name}'")
                else:
                    raise RuntimeError(f"Classe '{class_name}' não encontrada")
            
            # Verifica se é função built-in
            elif node.name in self.builtin_functions:
                args = [self.visit(arg) for arg in node.args]
                return self.builtin_functions[node.name](args)
            elif node.name in self.variables and isinstance(self.variables[node.name], WaterfallLambda):
                # Chamada de função lambda
                lambda_func = self.variables[node.name]
                args = [self.visit(arg) for arg in node.args]
                return lambda_func.call(args)
            elif node.name in self.functions:
                func = self.functions[node.name]
                
                # Salva contexto atual
                old_vars = self.variables.copy()
                
                # Configura parâmetros
                for i, param in enumerate(func.params):
                    if i < len(node.args):
                        self.variables[param] = self.visit(node.args[i])
                
                try:
                    self.visit(func.body)
                    result = None  # Se não tem return, retorna None
                except ReturnException as ret:
                    result = ret.value
                
                # Restaura contexto
                self.variables = old_vars
                return result
            else:
                raise NameError(f"Função '{node.name}' não definida")
        
        elif isinstance(node, MethodCall):
            obj = self.visit(node.object_expr)
            method_name = node.method_name
            args = [self.visit(arg) for arg in node.args]
            
            # Métodos para objetos de classes definidas pelo usuário
            if isinstance(obj, WaterfallObject):
                return obj.call_method(method_name, args, self)
            
            # Métodos/funções de módulos
            elif isinstance(obj, WaterfallModule):
                if method_name in obj.exports:
                    export_item = obj.exports[method_name]
                    if hasattr(export_item, 'params'):  # É uma função
                        # Executa a função do módulo com acesso às variáveis do módulo
                        old_vars = self.variables.copy()
                        old_module = self.current_module
                        try:
                            # Configura contexto do módulo
                            self.current_module = obj
                            # Adiciona variáveis do módulo ao contexto atual
                            for var_name, var_value in obj.exports.items():
                                if not hasattr(var_value, 'params'):  # Não é função
                                    self.variables[var_name] = var_value
                            
                            # Configura parâmetros da função
                            for i, param in enumerate(export_item.params):
                                if i < len(args):
                                    self.variables[param] = args[i]
                            
                            # Executa corpo da função
                            try:
                                self.visit(export_item.body)
                                result = None  # Se não tem return, retorna None
                            except ReturnException as ret:
                                result = ret.value
                                
                            return result
                        finally:
                            # Restaura contexto
                            self.variables = old_vars
                            self.current_module = old_module
                    else:
                        # É uma propriedade - retorna o valor
                        return export_item
                else:
                    raise AttributeError(f"Módulo '{obj.name}' não exporta método '{method_name}'")
            
            # Métodos para estruturas de dados nativas
            elif isinstance(obj, (WaterfallStack, WaterfallQueue, WaterfallPriorityQueue, 
                              WaterfallLinkedList, WaterfallDoublyLinkedList, 
                              WaterfallBinaryTree, WaterfallGraph, WaterfallFile)):
                if hasattr(obj, method_name):
                    method = getattr(obj, method_name)
                    if callable(method):
                        try:
                            if method_name in ['enqueue'] and isinstance(obj, WaterfallPriorityQueue):
                                # PriorityQueue.enqueue(item, priority)
                                return method(args[0], args[1] if len(args) > 1 else 0)
                            elif method_name in ['add_edge'] and isinstance(obj, WaterfallGraph):
                                # Graph.add_edge(v1, v2, weight)
                                return method(args[0], args[1], args[2] if len(args) > 2 else 1)
                            elif args:
                                return method(*args)
                            else:
                                return method()
                        except Exception as e:
                            raise RuntimeError(f"Erro ao executar {method_name}: {str(e)}")
                    else:
                        return method
                else:
                    raise AttributeError(f"{type(obj).__name__} não tem método '{method_name}'")
            
            # Métodos de array
            elif isinstance(obj, list):
                if method_name == "length":
                    return len(obj)
                elif method_name == "push":
                    for arg in args:
                        obj.append(arg)
                    return len(obj)
                elif method_name == "pop":
                    return obj.pop() if obj else None
                elif method_name == "clear":
                    obj.clear()
                    return None
                else:
                    raise AttributeError(f"Array não tem método '{method_name}'")
            
            # Métodos de string
            elif isinstance(obj, str):
                if method_name == "length":
                    return len(obj)
                elif method_name == "upper":
                    return obj.upper()
                elif method_name == "lower":
                    return obj.lower()
                elif method_name == "split":
                    separator = args[0] if args else " "
                    return obj.split(separator)
                else:
                    raise AttributeError(f"String não tem método '{method_name}'")
            
            else:
                raise TypeError(f"Objeto não suporta métodos: {type(obj)}")
        
        elif isinstance(node, ReturnStatement):
            value = self.visit(node.value) if node.value else None
            raise ReturnException(value)
        
        elif isinstance(node, ArrayAccess):
            array = self.visit(node.array)
            index = self.visit(node.index)
            
            if isinstance(array, list) and isinstance(index, int):
                if 0 <= index < len(array):
                    return array[index]
                else:
                    raise WaterfallIndexError(f"Índice {index} fora do range do array (tamanho: {len(array)})")
            elif isinstance(array, dict):
                # Suporte para dicionários
                if index in array:
                    return array[index]
                else:
                    raise WaterfallIndexError(f"Chave '{index}' não encontrada no dicionário")
            elif isinstance(array, tuple) and isinstance(index, int):
                # Suporte para tuplas
                if 0 <= index < len(array):
                    return array[index]
                else:
                    raise IndexError(f"Índice {index} fora do range da tupla")
            else:
                raise TypeError(f"Tipo {type(array)} não suporta acesso por índice")
        
        elif isinstance(node, UnaryOp):
            operand = self.visit(node.operand)
            if node.op == "!":
                return not operand
        
        elif isinstance(node, Block):
            for stmt in node.statements:
                self.visit(stmt)
        
        elif isinstance(node, BinaryOp):
            left = self.visit(node.left)
            right = self.visit(node.right)
            
            if node.op == "+":
                # Conversão automática para concatenação de strings
                if isinstance(left, str) or isinstance(right, str):
                    return str(left) + str(right)
                return left + right
            elif node.op == "-":
                return left - right
            elif node.op == "*":
                return left * right
            elif node.op == "/":
                if right == 0:
                    raise WaterfallDivisionByZeroError("Divisão por zero não é permitida")
                return left / right
            elif node.op == "%":
                if right == 0:
                    raise WaterfallDivisionByZeroError("Módulo por zero não é permitido")
                return left % right
            elif node.op == "==":
                return left == right
            elif node.op == "!=":
                return left != right
            elif node.op == "<":
                return left < right
            elif node.op == ">":
                return left > right
            elif node.op == "<=":
                return left <= right
            elif node.op == ">=":
                return left >= right
            elif node.op == "&&":
                return left and right
            elif node.op == "||":
                return left or right
        
        elif isinstance(node, Number):
            return node.value
        
        elif isinstance(node, String):
            return node.value
        
        elif isinstance(node, Boolean):
            return node.value
        
        elif isinstance(node, Array):
            return [self.visit(elem) for elem in node.elements]
        
        elif isinstance(node, ListComprehension):
            # List comprehension: [expression for variable in iterable for var2 in iterable2 where condition]
            def evaluate_nested_loops(var_iter_pairs, current_vars):
                if not var_iter_pairs:
                    # Chegou ao fim, verifica condição e avalia expressão
                    if node.condition is None or self.visit(node.condition):
                        return [self.visit(node.expression)]
                    else:
                        return []
                
                # Processa próximo loop
                var, iterable_expr = var_iter_pairs[0]
                remaining_pairs = var_iter_pairs[1:]
                
                iterable_value = self.visit(iterable_expr)
                if not isinstance(iterable_value, (list, tuple, str)):
                    raise TypeError(f"Objeto de tipo {type(iterable_value)} não é iterável")
                
                result = []
                old_var_value = self.variables.get(var)
                
                try:
                    for item in iterable_value:
                        self.variables[var] = item
                        result.extend(evaluate_nested_loops(remaining_pairs, current_vars + [var]))
                finally:
                    if old_var_value is not None:
                        self.variables[var] = old_var_value
                    elif var in self.variables:
                        del self.variables[var]
                
                return result
            
            # Prepara lista de pares (variável, iterável)
            var_iter_pairs = [(node.variable, node.iterable)]
            var_iter_pairs.extend(node.nested_fors)
            
            # Executa loops aninhados
            return evaluate_nested_loops(var_iter_pairs, [])
        
        elif isinstance(node, LambdaExpression):
            # Lambda expression: cria uma função anônima
            return WaterfallLambda(node.params, node.body, self)
        
        elif isinstance(node, Dictionary):
            result = {}
            for key_node, value_node in node.pairs:
                key = self.visit(key_node)
                value = self.visit(value_node)
                result[key] = value
            return result
        
        elif isinstance(node, Tuple):
            # Tuplas são imutáveis - retornamos uma tupla Python
            return tuple(self.visit(elem) for elem in node.elements)
        
        elif isinstance(node, Variable):
            # Verifica se é acesso a propriedade estática (ClassName.property)
            if "." in node.name:
                class_name, property_name = node.name.split(".", 1)
                if class_name in self.classes:
                    class_def = self.classes[class_name]
                    if property_name in class_def.properties:
                        prop_def = class_def.properties[property_name]
                        if prop_def.is_static:
                            if property_name in class_def.static_properties:
                                return class_def.static_properties[property_name]
                            elif prop_def.value is not None:
                                # Avaliar valor padrão
                                value = self.visit(prop_def.value)
                                class_def.static_properties[property_name] = value
                                return value
                            else:
                                return None
                        else:
                            raise RuntimeError(f"Propriedade '{property_name}' não é estática")
                    else:
                        raise RuntimeError(f"Propriedade '{property_name}' não encontrada na classe '{class_name}'")
                else:
                    raise RuntimeError(f"Classe '{class_name}' não encontrada")
            
            # Verifica primeiro se é uma constante
            elif node.name in self.constants:
                return self.constants[node.name]
            # Verifica se é uma variável ponteiro
            elif node.name in self.pointer_variables:
                return self.pointer_variables[node.name].get_value()
            # Verifica se é um módulo importado
            elif node.name in self.imported_modules:
                return self.imported_modules[node.name]
            elif node.name in self.variables:
                return self.variables[node.name]
            else:
                raise NameError(f"Variável '{node.name}' não definida")
        
        elif isinstance(node, TernaryOp):
            # Operador ternário: condition ? true_expr : false_expr
            condition = self.visit(node.condition)
            if condition:
                return self.visit(node.true_expr)
            else:
                return self.visit(node.false_expr)
        
        # === ORIENTAÇÃO A OBJETOS ===
        elif isinstance(node, ClassDef):
            # Definir classe
            methods = {}
            properties = {}
            constructor = None
            
            # Buscar superclasse se existir
            superclass = None
            if node.superclass:
                if node.superclass in self.classes:
                    superclass = self.classes[node.superclass]
                else:
                    raise RuntimeError(f"Superclasse '{node.superclass}' não encontrada")
            
            # Processar membros da classe
            for member in node.body:
                if isinstance(member, MethodDef):
                    methods[member.name] = member
                elif isinstance(member, PropertyDef):
                    properties[member.name] = member
                elif isinstance(member, ConstructorDef):
                    constructor = member
            
            # Criar classe
            class_obj = WaterfallClass(
                node.name, superclass, node.interfaces, methods, 
                properties, constructor, node.is_abstract, self
            )
            
            self.classes[node.name] = class_obj
            return class_obj
        
        elif isinstance(node, InterfaceDef):
            # Definir interface
            methods = {}
            for member in node.body:
                if isinstance(member, MethodDef):
                    methods[member.name] = member
            
            interface_obj = WaterfallInterface(node.name, methods)
            self.interfaces[node.name] = interface_obj
            return interface_obj
        
        elif isinstance(node, NewExpression):
            # Criar nova instância: new ClassName(args)
            if node.class_name not in self.classes:
                raise RuntimeError(f"Classe '{node.class_name}' não encontrada")
            
            class_def = self.classes[node.class_name]
            args = [self.visit(arg) for arg in node.args]
            return class_def.create_instance(args)
        
        elif isinstance(node, ThisExpression):
            # Referência à instância atual
            if self.current_instance is None:
                raise RuntimeError("'this' usado fora de contexto de classe")
            return self.current_instance
        
        elif isinstance(node, SuperExpression):
            # Chamada ao método/construtor da classe pai
            if self.current_instance is None:
                raise RuntimeError("'super' usado fora de contexto de classe")
            
            superclass = self.current_instance.class_def.superclass
            if not superclass:
                raise RuntimeError("Classe não possui superclasse")
            
            if node.method_name == "constructor":
                # Chamada ao construtor pai
                args = [self.visit(arg) for arg in node.args] if node.args else []
                superclass.call_constructor(self.current_instance, args)
                return None
            elif node.method_name:
                # Chamada ao método pai
                args = [self.visit(arg) for arg in node.args] if node.args else []
                method_def = superclass.get_method(node.method_name)
                if not method_def:
                    raise RuntimeError(f"Método '{node.method_name}' não encontrado na superclasse")
                
                # Executar método no contexto atual
                old_vars = self.variables.copy()
                try:
                    for param, arg in zip(method_def.params, args):
                        self.variables[param] = arg
                    
                    if method_def.body:
                        return self.visit(method_def.body)
                except ReturnException as e:
                    return e.value
                finally:
                    self.variables = old_vars
            
            return superclass
        
        elif isinstance(node, PropertyAccess):
            # Acesso a propriedade: objeto.propriedade
            obj = self.visit(node.object_expr)
            
            if isinstance(obj, WaterfallObject):
                return obj.get_property(node.property_name)
            elif isinstance(obj, WaterfallExceptionObject):
                return obj.get_property(node.property_name)
            elif isinstance(obj, WaterfallModule):
                # Acesso a exportações do módulo
                if node.property_name in obj.exports:
                    return obj.exports[node.property_name]
                else:
                    raise AttributeError(f"Módulo '{obj.name}' não exporta '{node.property_name}'")
            else:
                raise TypeError(f"Tipo {type(obj)} não possui propriedades")
        
        elif isinstance(node, InstanceofExpression):
            # Verificação de tipo: objeto instanceof ClassName
            obj = self.visit(node.expression)
            
            if isinstance(obj, WaterfallObject):
                return obj.isinstance_of(node.class_name)
            else:
                return False
        
        elif isinstance(node, TryStatement):
            # Tratamento de exceções: try-catch-finally
            try:
                # Executa o bloco try
                result = None
                for stmt in node.try_block.statements:
                    result = self.visit(stmt)
                return result
                
            except WaterfallException as e:
                # Procura o catch apropriado
                for catch_block in node.catch_blocks:
                    if catch_block.exception_type is None or e.exception_type == catch_block.exception_type:
                        # Cria objeto de exceção para Waterfall
                        old_value = self.variables.get(catch_block.exception_name)
                        self.variables[catch_block.exception_name] = WaterfallExceptionObject(e.exception_type, e.message)
                        
                        try:
                            # Executa o bloco catch
                            result = None
                            for stmt in catch_block.block.statements:
                                result = self.visit(stmt)
                            break
                        finally:
                            # Restaura variável anterior
                            if old_value is not None:
                                self.variables[catch_block.exception_name] = old_value
                            else:
                                del self.variables[catch_block.exception_name]
                else:
                    # Nenhum catch apropriado encontrado, re-lança
                    raise
                    
            except Exception as e:
                # Exceção Python normal - trata como RuntimeError
                waterfall_exception = WaterfallRuntimeError(str(e))
                
                # Procura catch genérico
                for catch_block in node.catch_blocks:
                    if catch_block.exception_type is None or catch_block.exception_type == "RuntimeError":
                        old_value = self.variables.get(catch_block.exception_name)
                        self.variables[catch_block.exception_name] = WaterfallExceptionObject("RuntimeError", str(e))
                        
                        try:
                            result = None
                            for stmt in catch_block.block.statements:
                                result = self.visit(stmt)
                            break
                        finally:
                            if old_value is not None:
                                self.variables[catch_block.exception_name] = old_value
                            else:
                                del self.variables[catch_block.exception_name]
                else:
                    # Re-lança como WaterfallException
                    raise waterfall_exception
                    
            finally:
                # Executa bloco finally se existir
                if node.finally_block:
                    for stmt in node.finally_block.block.statements:
                        self.visit(stmt)
        
        elif isinstance(node, ThrowStatement):
            # Lança exceção: throw expressao
            value = self.visit(node.expression)
            
            if isinstance(value, dict) and 'type' in value and 'message' in value:
                # Objeto de exceção estruturado
                raise WaterfallCustomException(value['message'], value['type'])
            elif isinstance(value, str):
                # String simples - cria RuntimeError
                raise WaterfallRuntimeError(value)
            else:
                # Outros tipos - converte para string
                raise WaterfallRuntimeError(str(value))
        
        elif isinstance(node, ImportStatement):
            """Processa declarações de import"""
            try:
                if node.alias:
                    # import module as alias
                    module = self.module_manager.import_module(node.module_path, self.current_module)
                    self.imported_modules[node.alias] = module
                elif node.imported_items:
                    # from module import item1, item2
                    module = self.module_manager.import_module(node.module_path, self.current_module)
                    for item in node.imported_items:
                        if item in module.exports:
                            # Importa o item específico para o escopo atual
                            export_item = module.exports[item]
                            if hasattr(export_item, 'params'):  # É uma função
                                self.functions[item] = export_item
                            else:
                                self.variables[item] = export_item
                        else:
                            raise WaterfallException(f"Item '{item}' não encontrado nas exportações do módulo '{node.module_path}'")
                else:
                    # import module
                    module = self.module_manager.import_module(node.module_path, self.current_module)
                    self.imported_modules[node.module_path] = module
                    
            except Exception as e:
                waterfall_exception = WaterfallException(f"Erro ao importar módulo '{node.module_path}': {str(e)}")
                waterfall_exception.error_type = "ImportError"
                raise waterfall_exception
        
        elif isinstance(node, ExportStatement):
            """Processa declarações de export"""
            try:
                if not self.current_module:
                    raise WaterfallException("Export só pode ser usado dentro de um módulo")
                
                if node.exported_items:
                    # export { item1, item2 }
                    for item in node.exported_items:
                        if item in self.variables:
                            self.current_module.exports[item] = self.variables[item]
                        elif item in self.functions:
                            self.current_module.exports[item] = self.functions[item]
                        elif item in self.classes:
                            self.current_module.exports[item] = self.classes[item]
                        else:
                            raise WaterfallException(f"Item '{item}' não encontrado para exportação")
                elif node.declaration:
                    # export let x = 5; ou export function foo() {}
                    result = self.visit(node.declaration)
                    # O item já foi definido no escopo, agora o exportamos
                    if hasattr(node.declaration, 'name'):
                        item_name = node.declaration.name
                        if item_name in self.variables:
                            self.current_module.exports[item_name] = self.variables[item_name]
                        elif item_name in self.functions:
                            self.current_module.exports[item_name] = self.functions[item_name]
                        elif item_name in self.classes:
                            self.current_module.exports[item_name] = self.classes[item_name]
                            
            except Exception as e:
                waterfall_exception = WaterfallException(f"Erro ao exportar: {str(e)}")
                waterfall_exception.error_type = "ExportError"
                raise waterfall_exception
        
        elif isinstance(node, ModuleDeclaration):
            """Processa declarações de módulo"""
            try:
                # Cria um novo módulo
                module = WaterfallModule(node.module_name)
                
                # Salva o contexto atual
                old_module = self.current_module
                old_variables = self.variables.copy()
                old_functions = self.functions.copy()
                old_classes = self.classes.copy()
                
                # Define o módulo atual
                self.current_module = module
                
                # Executa o corpo do módulo
                for statement in node.body:
                    self.visit(statement)
                
                # Registra o módulo no gerenciador
                self.module_manager.modules[node.module_name] = module
                
                # Restaura o contexto anterior
                self.current_module = old_module
                self.variables = old_variables
                self.functions = old_functions
                self.classes = old_classes
                
            except Exception as e:
                waterfall_exception = WaterfallException(f"Erro ao processar módulo '{node.module_name}': {str(e)}")
                waterfall_exception.error_type = "ModuleError"
                raise waterfall_exception
    
    def convert_type(self, value, target_type):
        """Converte o valor para o tipo especificado"""
        try:
            if target_type == "int":
                return int(value)
            elif target_type == "float":
                return float(value)
            elif target_type == "string":
                return str(value)
            elif target_type == "bool":
                return bool(value)
            else:
                return value
        except (ValueError, TypeError):
            raise TypeError(f"Não é possível converter {value} para {target_type}")

def interpret(ast):
    interpreter = Interpreter()
    interpreter.interpret(ast)

