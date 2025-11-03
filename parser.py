# parser.py
# Parser para Waterfall Language

class ASTNode:
    pass

# === CLASSES E OOP ===
class ClassDef(ASTNode):
    def __init__(self, name, superclass=None, interfaces=None, body=None, is_abstract=False):
        self.name = name
        self.superclass = superclass  # Nome da classe pai
        self.interfaces = interfaces or []  # Lista de interfaces implementadas
        self.body = body or []  # Lista de métodos e propriedades
        self.is_abstract = is_abstract

class InterfaceDef(ASTNode):
    def __init__(self, name, body=None):
        self.name = name
        self.body = body or []  # Lista de assinaturas de métodos

class MethodDef(ASTNode):
    def __init__(self, name, params, body, visibility='public', is_static=False, is_abstract=False, return_type=None):
        self.name = name
        self.params = params
        self.body = body
        self.visibility = visibility  # public, private, protected
        self.is_static = is_static
        self.is_abstract = is_abstract
        self.return_type = return_type

class PropertyDef(ASTNode):
    def __init__(self, name, value=None, var_type=None, visibility='public', is_static=False):
        self.name = name
        self.value = value
        self.var_type = var_type
        self.visibility = visibility
        self.is_static = is_static

class ConstructorDef(ASTNode):
    def __init__(self, params, body, visibility='public'):
        self.params = params
        self.body = body
        self.visibility = visibility

class NewExpression(ASTNode):
    def __init__(self, class_name, args):
        self.class_name = class_name
        self.args = args

class ThisExpression(ASTNode):
    pass

class SuperExpression(ASTNode):
    def __init__(self, method_name=None, args=None):
        self.method_name = method_name
        self.args = args

class TryStatement(ASTNode):
    def __init__(self, try_block, catch_blocks, finally_block=None):
        self.try_block = try_block
        self.catch_blocks = catch_blocks  # Lista de CatchBlock
        self.finally_block = finally_block

class CatchBlock(ASTNode):
    def __init__(self, exception_type, exception_name, block):
        self.exception_type = exception_type  # Tipo da exceção (pode ser None para catch genérico)
        self.exception_name = exception_name  # Nome da variável da exceção
        self.block = block

class FinallyBlock(ASTNode):
    def __init__(self, block):
        self.block = block

class ThrowStatement(ASTNode):
    def __init__(self, expression):
        self.expression = expression  # Expressão que gera a exceção

class ImportStatement(ASTNode):
    def __init__(self, module_path, imported_items=None, alias=None):
        self.module_path = module_path  # Caminho do módulo
        self.imported_items = imported_items or []  # Lista de itens específicos (from ... import ...)
        self.alias = alias  # Alias para o módulo (import ... as ...)

class ExportStatement(ASTNode):
    def __init__(self, exported_items=None, declaration=None):
        self.exported_items = exported_items or []  # Lista de itens exportados
        self.declaration = declaration  # Declaração sendo exportada

class ModuleDeclaration(ASTNode):
    def __init__(self, module_name, body=None):
        self.module_name = module_name  # Nome do módulo
        self.body = body or []  # Corpo do módulo (lista de statements)

class ListComprehension(ASTNode):
    def __init__(self, expression, variable, iterable, condition=None, nested_fors=None):
        self.expression = expression  # Expressão a ser avaliada para cada item
        self.variable = variable  # Variável de iteração
        self.iterable = iterable  # Lista/iterável para percorrer
        self.condition = condition  # Condição opcional (where clause)
        self.nested_fors = nested_fors or []  # Lista de (variable, iterable) para fors aninhados

class LambdaExpression(ASTNode):
    def __init__(self, params, body):
        self.params = params  # Lista de parâmetros
        self.body = body  # Corpo da lambda (expressão ou bloco)

class InstanceofExpression(ASTNode):
    def __init__(self, expression, class_name):
        self.expression = expression
        self.class_name = class_name

class PropertyAccess(ASTNode):
    def __init__(self, object_expr, property_name):
        self.object_expr = object_expr
        self.property_name = property_name

# === NODES EXISTENTES ===

class Assignment(ASTNode):
    def __init__(self, name, value, var_type=None, is_pointer=False):
        self.name = name
        self.value = value
        self.var_type = var_type
        self.is_pointer = is_pointer  # True se for uma variável ponteiro

class PointerAssignment(ASTNode):
    def __init__(self, name, expression, var_type=None):
        self.name = name
        self.expression = expression  # Expressão que será reavaliada sempre
        self.var_type = var_type

class SwitchStatement(ASTNode):
    def __init__(self, expression, cases, default_case=None):
        self.expression = expression
        self.cases = cases  # Lista de (valor, statements)
        self.default_case = default_case

class CaseClause(ASTNode):
    def __init__(self, value, statements):
        self.value = value
        self.statements = statements

class TernaryOp(ASTNode):
    def __init__(self, condition, true_expr, false_expr):
        self.condition = condition
        self.true_expr = true_expr
        self.false_expr = false_expr

class ConstantDeclaration(ASTNode):
    def __init__(self, name, value, var_type=None):
        self.name = name
        self.value = value
        self.var_type = var_type

class IfStatement(ASTNode):
    def __init__(self, condition, then_body, else_body=None):
        self.condition = condition
        self.then_body = then_body
        self.else_body = else_body

class WhileLoop(ASTNode):
    def __init__(self, condition, body):
        self.condition = condition
        self.body = body

class ForLoop(ASTNode):
    def __init__(self, init, condition, increment, body):
        self.init = init
        self.condition = condition
        self.increment = increment
        self.body = body

class ForEachLoop(ASTNode):
    def __init__(self, variable, iterable, body):
        self.variable = variable
        self.iterable = iterable
        self.body = body

class FunctionDef(ASTNode):
    def __init__(self, name, params, body):
        self.name = name
        self.params = params
        self.body = body

class FunctionCall(ASTNode):
    def __init__(self, name, args):
        self.name = name
        self.args = args

class ReturnStatement(ASTNode):
    def __init__(self, value=None):
        self.value = value

class ArrayAccess(ASTNode):
    def __init__(self, array, index):
        self.array = array
        self.index = index

class UnaryOp(ASTNode):
    def __init__(self, op, operand):
        self.op = op
        self.operand = operand

class BreakStatement(ASTNode):
    pass

class ContinueStatement(ASTNode):
    pass

class MethodCall(ASTNode):
    def __init__(self, object_expr, method_name, args):
        self.object_expr = object_expr
        self.method_name = method_name
        self.args = args

class Block(ASTNode):
    def __init__(self, statements):
        self.statements = statements

class BinaryOp(ASTNode):
    def __init__(self, left, op, right):
        self.left = left
        self.op = op
        self.right = right

class Number(ASTNode):
    def __init__(self, value, is_float=False):
        self.value = float(value) if is_float else int(value)
        self.is_float = is_float

class String(ASTNode):
    def __init__(self, value):
        self.value = value[1:-1]  # Remove as aspas

class Boolean(ASTNode):
    def __init__(self, value):
        self.value = value == "true"

class Array(ASTNode):
    def __init__(self, elements):
        self.elements = elements

class Dictionary(ASTNode):
    def __init__(self, pairs):
        self.pairs = pairs  # Lista de tuplas (key, value)

class Tuple(ASTNode):
    def __init__(self, elements):
        self.elements = elements  # Lista de elementos da tupla

class Variable(ASTNode):
    def __init__(self, name):
        self.name = name

class Parser:
    def __init__(self, tokens):
        self.tokens = list(tokens)
        self.pos = 0
    
    def current_token(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None
    
    def eat(self, expected_type):
        token = self.current_token()
        if token and token[0] == expected_type:
            self.pos += 1
            return token
        raise SyntaxError(f"Esperado {expected_type}, encontrado {token}")
    
    def parse(self):
        statements = []
        while self.current_token():
            stmt = self.statement()
            statements.append(stmt)
        return statements
    
    def statement(self):
        # Reconhece: [tipo] nome = expressao; | if | while | for | met | return | break | continue | class | interface
        token = self.current_token()
        
        if token and token[0] == "KEYWORD":
            if token[1] == "if":
                return self.if_statement()
            elif token[1] == "while":
                return self.while_statement()
            elif token[1] == "for":
                return self.for_statement()
            elif token[1] == "foreach":
                return self.foreach_statement()
            elif token[1] == "switch":
                return self.switch_statement()
            elif token[1] == "met":
                return self.function_def()
            elif token[1] == "class":
                return self.class_def()
            elif token[1] == "abstract":
                return self.class_def()  # Classes abstratas também usam class_def
            elif token[1] == "interface":
                return self.interface_def()
            elif token[1] == "const":
                return self.const_declaration()
            elif token[1] == "let":
                return self.let_declaration()
            elif token[1] == "return":
                return self.return_statement()
            elif token[1] == "break":
                self.eat("KEYWORD")
                self.eat("SEMICOLON")
                return BreakStatement()
            elif token[1] == "continue":
                self.eat("KEYWORD")
                self.eat("SEMICOLON")
                return ContinueStatement()
            elif token[1] == "try":
                return self.try_statement()
            elif token[1] == "throw":
                return self.throw_statement()
            elif token[1] == "import":
                return self.import_statement()
            elif token[1] == "from":
                return self.from_import_statement()
            elif token[1] == "export":
                return self.export_statement()
            elif token[1] == "module":
                return self.module_declaration()
        
        # Declaração de variável com tipo opcional ou statement com this/super
        var_type = None
        if token and token[0] == "TYPE":
            var_type = self.eat("TYPE")[1]
            token = self.current_token()
        
        if token and token[0] == "ID":
            # Pode ser assignment ou chamada de função/método
            name = self.eat("ID")[1]
            next_token = self.current_token()
            
            if next_token and next_token[0] == "EQ":
                # Assignment: nome = expressao
                self.eat("EQ")
                value = self.expression()
                self.eat("SEMICOLON")
                return Assignment(name, value, var_type)
            elif next_token and next_token[0] == "ARROW":
                # Pointer Assignment: nome => expressao
                self.eat("ARROW")
                expression = self.expression()
                self.eat("SEMICOLON")
                return PointerAssignment(name, expression, var_type)
            elif next_token and next_token[0] == "LPAREN":
                # Chamada de função: nome(args);
                self.eat("LPAREN")
                args = []
                while self.current_token() and self.current_token()[0] != "RPAREN":
                    args.append(self.expression())
                    if self.current_token() and self.current_token()[0] == "COMMA":
                        self.eat("COMMA")
                    elif self.current_token() and self.current_token()[0] != "RPAREN":
                        raise SyntaxError("Esperado ',' ou ')' nos argumentos")
                self.eat("RPAREN")
                self.eat("SEMICOLON")
                # Retorna como statement (não assignment)
                return FunctionCall(name, args)
            elif next_token and next_token[0] == "LBRACKET":
                # Acesso/Assignment de array: nome[index] = valor
                self.eat("LBRACKET")
                index = self.expression()
                self.eat("RBRACKET")
                
                if self.current_token() and self.current_token()[0] == "EQ":
                    # Assignment: nome[index] = valor
                    self.eat("EQ")
                    value = self.expression()
                    self.eat("SEMICOLON")
                    # Criar um assignment especial para acesso a array
                    array_access = ArrayAccess(Variable(name), index)
                    return Assignment(array_access, value, var_type)
                else:
                    # É só um acesso, não um assignment - invalid como statement
                    raise SyntaxError("Acesso a array/dicionário deve ser parte de uma expressão ou assignment")
            elif next_token and next_token[0] == "DOT":
                # Chamada de método ou assignment de propriedade: nome.método(args); ou nome.prop = valor;
                self.eat("DOT")
                member_name = self.eat("ID")[1]
                
                if self.current_token() and self.current_token()[0] == "LPAREN":
                    # Chamada de método
                    self.eat("LPAREN")
                    args = []
                    while self.current_token() and self.current_token()[0] != "RPAREN":
                        args.append(self.expression())
                        if self.current_token() and self.current_token()[0] == "COMMA":
                            self.eat("COMMA")
                        elif self.current_token() and self.current_token()[0] != "RPAREN":
                            raise SyntaxError("Esperado ',' ou ')' nos argumentos do método")
                    self.eat("RPAREN")
                    self.eat("SEMICOLON")
                    return MethodCall(Variable(name), member_name, args)
                elif self.current_token() and self.current_token()[0] == "EQ":
                    # Assignment de propriedade: nome.prop = valor
                    self.eat("EQ")
                    value = self.expression()
                    self.eat("SEMICOLON")
                    prop_access = PropertyAccess(Variable(name), member_name)
                    return Assignment(prop_access, value, var_type)
                else:
                    self.eat("SEMICOLON")
                    return MethodCall(Variable(name), member_name, [])
            else:
                # Por enquanto, vamos aceitar apenas function calls e method calls em statements
                # Acesso a array será tratado em expressions
                raise SyntaxError(f"Statement inválido com ID: nome='{name}', next_token={next_token}")
        
        elif token and token[0] == "KEYWORD" and token[1] == "this":
            # this.property = value ou this.method()
            self.eat("KEYWORD")  # this
            self.eat("DOT")
            member_name = self.eat("ID")[1]
            
            if self.current_token() and self.current_token()[0] == "EQ":
                # Assignment: this.prop = valor
                self.eat("EQ")
                value = self.expression()
                self.eat("SEMICOLON")
                prop_access = PropertyAccess(ThisExpression(), member_name)
                return Assignment(prop_access, value, var_type)
            elif self.current_token() and self.current_token()[0] == "LPAREN":
                # Chamada de método: this.method()
                self.eat("LPAREN")
                args = []
                while self.current_token() and self.current_token()[0] != "RPAREN":
                    args.append(self.expression())
                    if self.current_token() and self.current_token()[0] == "COMMA":
                        self.eat("COMMA")
                    elif self.current_token() and self.current_token()[0] != "RPAREN":
                        raise SyntaxError("Esperado ',' ou ')' nos argumentos do método")
                self.eat("RPAREN")
                self.eat("SEMICOLON")
                return MethodCall(ThisExpression(), member_name, args)
            else:
                # Acesso a propriedade sem parênteses - isso é inválido como statement
                # Mas pode ser válido em expressions
                raise SyntaxError("Acesso a propriedades deve ser parte de assignment ou expressão")
        
        elif token and token[0] == "KEYWORD" and token[1] == "super":
            # super() ou super.method()
            self.eat("KEYWORD")  # super
            
            if self.current_token() and self.current_token()[0] == "LPAREN":
                # Chamada do construtor pai: super()
                self.eat("LPAREN")
                args = []
                while self.current_token() and self.current_token()[0] != "RPAREN":
                    args.append(self.expression())
                    if self.current_token() and self.current_token()[0] == "COMMA":
                        self.eat("COMMA")
                    elif self.current_token() and self.current_token()[0] != "RPAREN":
                        raise SyntaxError("Esperado ',' ou ')' nos argumentos do super")
                self.eat("RPAREN")
                self.eat("SEMICOLON")
                # Retorna como uma expressão que será avaliada
                return SuperExpression("constructor", args)
            
            elif self.current_token() and self.current_token()[0] == "DOT":
                # Chamada de método pai: super.metodo()
                self.eat("DOT")
                method_name = self.eat("ID")[1]
                self.eat("LPAREN")
                args = []
                while self.current_token() and self.current_token()[0] != "RPAREN":
                    args.append(self.expression())
                    if self.current_token() and self.current_token()[0] == "COMMA":
                        self.eat("COMMA")
                    elif self.current_token() and self.current_token()[0] != "RPAREN":
                        raise SyntaxError("Esperado ',' ou ')' nos argumentos do método")
                self.eat("RPAREN")
                self.eat("SEMICOLON")
                return SuperExpression(method_name, args)
        
        raise SyntaxError(f"Statement inválido: {token}")
    
    def if_statement(self):
        # if (condition) { statements } [else if (condition) { statements }] [else { statements }]
        self.eat("KEYWORD")  # if
        self.eat("LPAREN")
        condition = self.expression()
        self.eat("RPAREN")
        then_body = self.block()
        
        else_body = None
        if self.current_token() and self.current_token()[0] == "KEYWORD" and self.current_token()[1] == "else":
            self.eat("KEYWORD")  # else
            # Verifica se é "else if"
            if (self.current_token() and self.current_token()[0] == "KEYWORD" and 
                self.current_token()[1] == "if"):
                # É um else if, trata como um novo if_statement
                else_body = [self.if_statement()]
            else:
                # É um else simples
                else_body = self.block()
        
        return IfStatement(condition, then_body, else_body)
    
    def while_statement(self):
        # while (condition) { statements }
        self.eat("KEYWORD")  # while
        self.eat("LPAREN")
        condition = self.expression()
        self.eat("RPAREN")
        body = self.block()
        return WhileLoop(condition, body)
    
    def for_statement(self):
        # for (init; condition; increment) { statements }
        self.eat("KEYWORD")  # for
        self.eat("LPAREN")
        
        # Init pode ser uma declaração de variável ou assignment
        token = self.current_token()
        if token and token[0] == "TYPE":
            # Declaração com tipo: int i = 0
            var_type = self.eat("TYPE")[1]
            name = self.eat("ID")[1]
            self.eat("EQ")
            value = self.expression()
            init = Assignment(name, value, var_type)
        elif token and token[0] == "KEYWORD" and token[1] == "let":
            # Declaração com let: let i = 0
            self.eat("KEYWORD")  # let
            name = self.eat("ID")[1]
            self.eat("EQ")
            value = self.expression()
            init = Assignment(name, value)
        else:
            # Assignment simples: i = 0
            name = self.eat("ID")[1]
            self.eat("EQ")
            value = self.expression()
            init = Assignment(name, value)
        
        self.eat("SEMICOLON")
        condition = self.expression()
        self.eat("SEMICOLON")
        increment = self.increment_statement()
        self.eat("RPAREN")
        body = self.block()
        return ForLoop(init, condition, increment, body)
    
    def foreach_statement(self):
        # foreach (variable in iterable) { statements }
        self.eat("KEYWORD")  # foreach
        self.eat("LPAREN")
        variable = self.eat("ID")[1]
        
        # Espera a palavra "in"
        if self.current_token()[0] == "KEYWORD" and self.current_token()[1] == "in":
            self.eat("KEYWORD")  # in
        else:
            raise SyntaxError("Esperado 'in' em foreach")
        
        iterable = self.expression()
        self.eat("RPAREN")
        body = self.block()
        return ForEachLoop(variable, iterable, body)
    
    def function_def(self):
        # met nome(param1, param2) { statements }
        self.eat("KEYWORD")  # met
        name = self.eat("ID")[1]
        self.eat("LPAREN")
        
        params = []
        while self.current_token() and self.current_token()[0] != "RPAREN":
            params.append(self.eat("ID")[1])
            if self.current_token() and self.current_token()[0] == "COMMA":
                self.eat("COMMA")
            elif self.current_token() and self.current_token()[0] != "RPAREN":
                raise SyntaxError("Esperado ',' ou ')' na lista de parâmetros")
        
        self.eat("RPAREN")
        # Remover a necessidade do dois pontos
        body = self.block()
        return FunctionDef(name, params, body)
    
    def return_statement(self):
        # return [expression];
        self.eat("KEYWORD")  # return
        value = None
        if self.current_token() and self.current_token()[0] != "SEMICOLON":
            value = self.expression()
        self.eat("SEMICOLON")
        return ReturnStatement(value)
    
    def increment_statement(self):
        # var++ | var-- | var = expression
        token = self.current_token()
        if token and token[0] == "ID":
            var_name = self.eat("ID")[1]
            next_token = self.current_token()
            if next_token and next_token[0] == "INCREMENT":
                self.eat("INCREMENT")
                # Criar um assignment: var = var + 1
                return Assignment(var_name, BinaryOp(Variable(var_name), "+", Number("1")))
            elif next_token and next_token[0] == "DECREMENT":
                self.eat("DECREMENT")
                # Criar um assignment: var = var - 1
                return Assignment(var_name, BinaryOp(Variable(var_name), "-", Number("1")))
            else:
                # Assignment normal: var = expression
                self.eat("EQ")
                value = self.expression()
                return Assignment(var_name, value)
        raise SyntaxError("Increment statement inválido")
    
    def expression(self):
        # Primeiro analisa operadores ternários: condition ? true_expr : false_expr
        condition = self.logical_expression()
        
        if self.current_token() and self.current_token()[0] == "QUESTION":
            self.eat("QUESTION")
            true_expr = self.expression()  # Permite ternários aninhados
            self.eat("COLON")
            false_expr = self.expression()  # Permite ternários aninhados
            return TernaryOp(condition, true_expr, false_expr)
        
        return condition
    
    def logical_expression(self):
        # Reconhece operadores lógicos: && ||
        left = self.comparison_expression()
        
        while self.current_token() and self.current_token()[0] in ["AND", "OR"]:
            op = self.eat(self.current_token()[0])[1]
            right = self.comparison_expression()
            left = BinaryOp(left, op, right)
        
        return left
    
    def comparison_expression(self):
        # Reconhece comparações: term == term | term != term | etc. | term instanceof ClassName
        left = self.arithmetic_expression()
        
        while self.current_token() and (self.current_token()[0] in ["EQ_EQ", "NE", "LT", "GT", "LE", "GE"] or 
                                       (self.current_token()[0] == "KEYWORD" and self.current_token()[1] == "instanceof")):
            token = self.current_token()
            
            if token[0] == "KEYWORD" and token[1] == "instanceof":
                self.eat("KEYWORD")  # instanceof
                class_name = self.eat("ID")[1]
                left = InstanceofExpression(left, class_name)
            else:
                op = self.eat(token[0])[1]
                right = self.arithmetic_expression()
                left = BinaryOp(left, op, right)
        
        return left
    
    def block(self):
        # { statement1; statement2; ... }
        self.eat("LBRACE")
        statements = []
        while self.current_token() and self.current_token()[0] != "RBRACE":
            stmt = self.statement()
            statements.append(stmt)
        self.eat("RBRACE")
        return Block(statements)
    
    def arithmetic_expression(self):
        # Reconhece: termo + termo | termo - termo | termo
        left = self.term()
        
        while self.current_token() and self.current_token()[0] in ["PLUS", "MINUS"]:
            op = self.eat(self.current_token()[0])[1]
            right = self.term()
            left = BinaryOp(left, op, right)
        
        return left
    
    def term(self):
        # Reconhece: fator * fator | fator / fator | fator % fator | fator
        left = self.factor()
        
        while self.current_token() and self.current_token()[0] in ["MULT", "DIV", "MOD"]:
            op = self.eat(self.current_token()[0])[1]
            right = self.factor()
            left = BinaryOp(left, op, right)
        
        return left
    
    def factor(self):
        # Reconhece: NUMBER | FLOAT | STRING | BOOL | ARRAY | ID | function_call | array_access | unary | (expression) | new | this | super
        token = self.current_token()
        
        # Palavras-chave especiais de OOP
        if token and token[0] == "KEYWORD":
            if token[1] == "new":
                # new ClassName(args)
                self.eat("KEYWORD")  # new
                class_name = self.eat("ID")[1]
                self.eat("LPAREN")
                
                args = []
                while self.current_token() and self.current_token()[0] != "RPAREN":
                    args.append(self.expression())
                    if self.current_token() and self.current_token()[0] == "COMMA":
                        self.eat("COMMA")
                    elif self.current_token() and self.current_token()[0] != "RPAREN":
                        raise SyntaxError("Esperado ',' ou ')' nos argumentos do construtor")
                
                self.eat("RPAREN")
                return NewExpression(class_name, args)
            
            elif token[1] == "this":
                # this ou this.propriedade ou this.metodo()
                self.eat("KEYWORD")  # this
                
                if self.current_token() and self.current_token()[0] == "DOT":
                    self.eat("DOT")
                    property_name = self.eat("ID")[1]
                    
                    # Verifica se é chamada de método
                    if self.current_token() and self.current_token()[0] == "LPAREN":
                        self.eat("LPAREN")
                        args = []
                        while self.current_token() and self.current_token()[0] != "RPAREN":
                            args.append(self.expression())
                            if self.current_token() and self.current_token()[0] == "COMMA":
                                self.eat("COMMA")
                            elif self.current_token() and self.current_token()[0] != "RPAREN":
                                raise SyntaxError("Esperado ',' ou ')' nos argumentos do método")
                        self.eat("RPAREN")
                        return MethodCall(ThisExpression(), property_name, args)
                    else:
                        # Acesso a propriedade
                        return PropertyAccess(ThisExpression(), property_name)
                else:
                    return ThisExpression()
            
            elif token[1] == "super":
                # super() ou super.metodo()
                self.eat("KEYWORD")  # super
                
                if self.current_token() and self.current_token()[0] == "LPAREN":
                    # Chamada do construtor pai: super()
                    self.eat("LPAREN")
                    args = []
                    while self.current_token() and self.current_token()[0] != "RPAREN":
                        args.append(self.expression())
                        if self.current_token() and self.current_token()[0] == "COMMA":
                            self.eat("COMMA")
                        elif self.current_token() and self.current_token()[0] != "RPAREN":
                            raise SyntaxError("Esperado ',' ou ')' nos argumentos do super")
                    self.eat("RPAREN")
                    return SuperExpression("constructor", args)
                
                elif self.current_token() and self.current_token()[0] == "DOT":
                    # Chamada de método pai: super.metodo()
                    self.eat("DOT")
                    method_name = self.eat("ID")[1]
                    self.eat("LPAREN")
                    args = []
                    while self.current_token() and self.current_token()[0] != "RPAREN":
                        args.append(self.expression())
                        if self.current_token() and self.current_token()[0] == "COMMA":
                            self.eat("COMMA")
                        elif self.current_token() and self.current_token()[0] != "RPAREN":
                            raise SyntaxError("Esperado ',' ou ')' nos argumentos do método")
                    self.eat("RPAREN")
                    return SuperExpression(method_name, args)
                
                else:
                    return SuperExpression()
            
            elif token[1] == "lambda":
                # Lambda expression: lambda param1, param2: expression
                self.eat("KEYWORD")  # lambda
                
                # Parse parameters
                params = []
                while self.current_token() and self.current_token()[0] != "COLON":
                    if self.current_token()[0] == "ID":
                        params.append(self.eat("ID")[1])
                        if self.current_token() and self.current_token()[0] == "COMMA":
                            self.eat("COMMA")
                        elif self.current_token() and self.current_token()[0] != "COLON":
                            raise SyntaxError("Esperado ',' ou ':' na definição lambda")
                    else:
                        raise SyntaxError("Esperado nome de parâmetro na lambda")
                
                if not self.current_token() or self.current_token()[0] != "COLON":
                    raise SyntaxError("Esperado ':' após parâmetros da lambda")
                self.eat("COLON")
                
                # Parse body expression
                body = self.expression()
                return LambdaExpression(params, body)
        
        # Operador unário ! ou MINUS para números negativos
        if token and token[0] == "NOT":
            op = self.eat("NOT")[1]
            operand = self.factor()
            return UnaryOp(op, operand)
        elif token and token[0] == "MINUS":
            # Números negativos ou operador unário
            self.eat("MINUS")
            next_token = self.current_token()
            if next_token and next_token[0] == "NUMBER":
                return Number("-" + self.eat("NUMBER")[1])
            elif next_token and next_token[0] == "FLOAT":
                return Number("-" + self.eat("FLOAT")[1], is_float=True)
            else:
                # Operador unário negativo
                return UnaryOp("-", self.factor())
        
        elif token and token[0] == "NUMBER":
            return Number(self.eat("NUMBER")[1])
        elif token and token[0] == "FLOAT":
            return Number(self.eat("FLOAT")[1], is_float=True)
        elif token and token[0] == "STRING":
            return String(self.eat("STRING")[1])
        elif token and token[0] == "BOOL":
            return Boolean(self.eat("BOOL")[1])
        elif token and token[0] == "LBRACKET":
            # Array ou List Comprehension: [elem1, elem2, ...] ou [expr for var in iterable where condition]
            self.eat("LBRACKET")
            
            # Se vazio, é array vazio
            if self.current_token() and self.current_token()[0] == "RBRACKET":
                self.eat("RBRACKET")
                return Array([])
            
            # Parse primeira expressão
            first_expr = self.expression()
            
            # Verifica se é list comprehension verificando se próximo token é 'for'
            if self.current_token() and self.current_token()[0] == "KEYWORD" and self.current_token()[1] == "for":
                # É list comprehension
                self.eat("KEYWORD")  # for
                variable = self.eat("ID")[1]  # variável de iteração
                
                if not (self.current_token() and self.current_token()[0] == "KEYWORD" and self.current_token()[1] == "in"):
                    raise SyntaxError("Esperado 'in' em list comprehension")
                    
                self.eat("KEYWORD")  # in
                iterable = self.expression()
                
                # Verifica se há fors aninhados adicionais
                nested_fors = []
                while self.current_token() and self.current_token()[0] == "KEYWORD" and self.current_token()[1] == "for":
                    self.eat("KEYWORD")  # for
                    nested_var = self.eat("ID")[1]
                    
                    if not (self.current_token() and self.current_token()[0] == "KEYWORD" and self.current_token()[1] == "in"):
                        raise SyntaxError("Esperado 'in' em for aninhado")
                    
                    self.eat("KEYWORD")  # in
                    nested_iterable = self.expression()
                    nested_fors.append((nested_var, nested_iterable))
                
                # Verifica se tem condição (where clause)
                condition = None
                if self.current_token() and self.current_token()[0] == "KEYWORD" and self.current_token()[1] == "where":
                    self.eat("KEYWORD")  # where
                    condition = self.expression()
                
                self.eat("RBRACKET")
                return ListComprehension(first_expr, variable, iterable, condition, nested_fors)
            else:
                # É array normal, continue parseando elementos
                elements = [first_expr]
                while self.current_token() and self.current_token()[0] == "COMMA":
                    self.eat("COMMA")
                    if self.current_token() and self.current_token()[0] != "RBRACKET":
                        elements.append(self.expression())
                
                self.eat("RBRACKET")
                return Array(elements)
        elif token and token[0] == "LBRACE":
            # Dicionário: {"key": value, "key2": value2}
            self.eat("LBRACE")
            pairs = []
            while self.current_token() and self.current_token()[0] != "RBRACE":
                # Chave (string ou identificador)
                key_token = self.current_token()
                if key_token[0] == "STRING":
                    key = String(self.eat("STRING")[1])
                elif key_token[0] == "ID":
                    key = String('"' + self.eat("ID")[1] + '"')  # Converte para string
                else:
                    raise SyntaxError("Chave do dicionário deve ser string ou identificador")
                
                self.eat("COLON")
                value = self.expression()
                pairs.append((key, value))
                
                if self.current_token() and self.current_token()[0] == "COMMA":
                    self.eat("COMMA")
                elif self.current_token() and self.current_token()[0] != "RBRACE":
                    raise SyntaxError("Esperado ',' ou '}' no dicionário")
            self.eat("RBRACE")
            return Dictionary(pairs)
        elif token and token[0] == "LPAREN":
            # Pode ser uma expressão entre parênteses ou uma tupla
            self.eat("LPAREN")
            
            # Verifica se é uma tupla vazia
            if self.current_token() and self.current_token()[0] == "RPAREN":
                self.eat("RPAREN")
                return Tuple([])  # Tupla vazia
            
            first_expr = self.expression()
            
            # Se há vírgula, é uma tupla
            if self.current_token() and self.current_token()[0] == "COMMA":
                elements = [first_expr]
                while self.current_token() and self.current_token()[0] == "COMMA":
                    self.eat("COMMA")
                    # Permite vírgula final
                    if self.current_token() and self.current_token()[0] == "RPAREN":
                        break
                    elements.append(self.expression())
                self.eat("RPAREN")
                return Tuple(elements)
            else:
                # É uma expressão entre parênteses
                self.eat("RPAREN")
                return first_expr
        elif token and token[0] == "ID":
            name = self.eat("ID")[1]
            next_token = self.current_token()
            
            # Chamada de função: nome(args)
            if next_token and next_token[0] == "LPAREN":
                self.eat("LPAREN")
                args = []
                while self.current_token() and self.current_token()[0] != "RPAREN":
                    args.append(self.expression())
                    if self.current_token() and self.current_token()[0] == "COMMA":
                        self.eat("COMMA")
                    elif self.current_token() and self.current_token()[0] != "RPAREN":
                        raise SyntaxError("Esperado ',' ou ')' nos argumentos")
                self.eat("RPAREN")
                return FunctionCall(name, args)
            
            # Acesso a array/método: nome[index] ou nome[index][index2] ou nome.método()
            elif next_token and next_token[0] == "LBRACKET":
                result = Variable(name)
                
                # Loop para permitir acesso aninhado: arr[0][1][2]
                while self.current_token() and self.current_token()[0] == "LBRACKET":
                    self.eat("LBRACKET")
                    index = self.expression()
                    self.eat("RBRACKET")
                    result = ArrayAccess(result, index)
                
                return result
            
            # Método de objeto: nome.método(args) ou nome.propriedade
            elif next_token and next_token[0] == "DOT":
                self.eat("DOT")
                member_name = self.eat("ID")[1]
                
                # Se tem parênteses, é uma chamada de método
                if self.current_token() and self.current_token()[0] == "LPAREN":
                    self.eat("LPAREN")
                    args = []
                    while self.current_token() and self.current_token()[0] != "RPAREN":
                        args.append(self.expression())
                        if self.current_token() and self.current_token()[0] == "COMMA":
                            self.eat("COMMA")
                        elif self.current_token() and self.current_token()[0] != "RPAREN":
                            raise SyntaxError("Esperado ',' ou ')' nos argumentos do método")
                    self.eat("RPAREN")
                    return MethodCall(Variable(name), member_name, args)
                else:
                    # Acesso a propriedade
                    return PropertyAccess(Variable(name), member_name)
            
            # Variável simples
            else:
                return Variable(name)
        elif token and token[0] == "KEYWORD" and token[1] in ["Stack", "Queue", "PriorityQueue", "LinkedList", "DoublyLinkedList", "BinaryTree", "Graph", "File"]:
            # Estruturas de dados como construtores
            name = self.eat("KEYWORD")[1]
            next_token = self.current_token()
            
            # Deve ter parênteses para ser um construtor
            if next_token and next_token[0] == "LPAREN":
                self.eat("LPAREN")
                args = []
                while self.current_token() and self.current_token()[0] != "RPAREN":
                    args.append(self.expression())
                    if self.current_token() and self.current_token()[0] == "COMMA":
                        self.eat("COMMA")
                    elif self.current_token() and self.current_token()[0] != "RPAREN":
                        raise SyntaxError("Esperado ',' ou ')' nos argumentos")
                self.eat("RPAREN")
                return FunctionCall(name, args)
            else:
                raise SyntaxError(f"Estrutura de dados '{name}' requer parênteses")
        
        raise SyntaxError(f"Fator inválido: {token}")
    
    def switch_statement(self):
        # switch (expression) { case valor: statements... default: statements... }
        self.eat("KEYWORD")  # switch
        self.eat("LPAREN")
        expression = self.expression()
        self.eat("RPAREN")
        self.eat("LBRACE")
        
        cases = []
        default_case = None
        
        while self.current_token() and self.current_token()[0] != "RBRACE":
            if self.current_token()[1] == "case":
                self.eat("KEYWORD")  # case
                value = self.expression()
                self.eat("COLON")
                
                statements = []
                while (self.current_token() and 
                       self.current_token()[0] != "RBRACE" and 
                       not (self.current_token()[0] == "KEYWORD" and 
                            self.current_token()[1] in ["case", "default"])):
                    statements.append(self.statement())
                
                cases.append(CaseClause(value, statements))
                
            elif self.current_token()[1] == "default":
                self.eat("KEYWORD")  # default
                self.eat("COLON")
                
                statements = []
                while (self.current_token() and 
                       self.current_token()[0] != "RBRACE" and 
                       not (self.current_token()[0] == "KEYWORD" and 
                            self.current_token()[1] in ["case", "default"])):
                    statements.append(self.statement())
                
                default_case = statements
                
        self.eat("RBRACE")
        return SwitchStatement(expression, cases, default_case)
    
    def const_declaration(self):
        # const [tipo] nome = valor;
        self.eat("KEYWORD")  # const
        
        var_type = None
        if self.current_token() and self.current_token()[0] == "TYPE":
            var_type = self.eat("TYPE")[1]
        
        name = self.eat("ID")[1]
        self.eat("EQ")
        value = self.expression()
        self.eat("SEMICOLON")
        
        return ConstantDeclaration(name, value, var_type)
    
    def let_declaration(self):
        # let [tipo] nome = valor;
        self.eat("KEYWORD")  # let
        
        var_type = None
        if self.current_token() and self.current_token()[0] == "TYPE":
            var_type = self.eat("TYPE")[1]
        
        name = self.eat("ID")[1]
        self.eat("EQ")
        value = self.expression()
        self.eat("SEMICOLON")
        
        return Assignment(name, value, var_type)
    
    def class_def(self):
        # [abstract] class Nome [extends SuperClasse] [implements Interface1, Interface2] { body }
        is_abstract = False
        
        # Verifica se é abstract
        if (self.current_token() and self.current_token()[0] == "KEYWORD" and 
            self.current_token()[1] == "abstract"):
            is_abstract = True
            self.eat("KEYWORD")  # abstract
        
        self.eat("KEYWORD")  # class
        name = self.eat("ID")[1]
        
        # Herança: extends SuperClasse OU : SuperClasse (sintaxe C#)
        superclass = None
        interfaces = []
        
        if (self.current_token() and self.current_token()[0] == "KEYWORD" and 
            self.current_token()[1] == "extends"):
            self.eat("KEYWORD")  # extends
            superclass = self.eat("ID")[1]
        elif (self.current_token() and self.current_token()[0] == "COLON"):
            # Sintaxe C#: class Filho : Pai OU class MinhaClasse : IInterface
            self.eat("COLON")  # :
            first_name = self.eat("ID")[1]
            
            # Se há vírgula depois, o primeiro é uma classe pai
            if self.current_token() and self.current_token()[0] == "COMMA":
                superclass = first_name
            else:
                # Se não há vírgula, pode ser classe pai ou interface
                # Vamos assumir que é classe pai por convenção
                # (Em projetos reais, isso seria determinado por análise semântica)
                superclass = first_name
        
        # Interfaces: implements Interface1, Interface2 OU após : Interface1, Interface2
        if (self.current_token() and self.current_token()[0] == "KEYWORD" and 
            self.current_token()[1] == "implements"):
            self.eat("KEYWORD")  # implements
            interfaces.append(self.eat("ID")[1])
            
            while self.current_token() and self.current_token()[0] == "COMMA":
                self.eat("COMMA")
                interfaces.append(self.eat("ID")[1])
        elif self.current_token() and self.current_token()[0] == "COMMA":
            # Sintaxe C#: class Filho : Pai, IInterface1, IInterface2
            while self.current_token() and self.current_token()[0] == "COMMA":
                self.eat("COMMA")
                interfaces.append(self.eat("ID")[1])
        
        # Corpo da classe
        self.eat("LBRACE")
        body = []
        
        while self.current_token() and self.current_token()[0] != "RBRACE":
            member = self.class_member()
            body.append(member)
        
        self.eat("RBRACE")
        
        return ClassDef(name, superclass, interfaces, body, is_abstract)
    
    def interface_def(self):
        # interface Nome { method signatures }
        self.eat("KEYWORD")  # interface
        name = self.eat("ID")[1]
        
        self.eat("LBRACE")
        body = []
        
        while self.current_token() and self.current_token()[0] != "RBRACE":
            # Assinatura de método: [tipo] met nome(params);
            return_type = None
            if self.current_token() and self.current_token()[0] == "TYPE":
                return_type = self.eat("TYPE")[1]
            
            self.eat("KEYWORD")  # met
            method_name = self.eat("ID")[1]
            self.eat("LPAREN")
            
            params = []
            while self.current_token() and self.current_token()[0] != "RPAREN":
                params.append(self.eat("ID")[1])
                if self.current_token() and self.current_token()[0] == "COMMA":
                    self.eat("COMMA")
                elif self.current_token() and self.current_token()[0] != "RPAREN":
                    raise SyntaxError("Esperado ',' ou ')' na lista de parâmetros")
            
            self.eat("RPAREN")
            self.eat("SEMICOLON")
            
            # Método abstrato (sem corpo)
            method = MethodDef(method_name, params, None, 'public', False, True, return_type)
            body.append(method)
        
        self.eat("RBRACE")
        
        return InterfaceDef(name, body)
    
    def try_statement(self):
        """Parse try-catch-finally statement"""
        self.eat("KEYWORD")  # try
        try_block = self.block()
        
        catch_blocks = []
        while self.current_token() and self.current_token()[1] == "catch":
            self.eat("KEYWORD")  # catch
            self.eat("LPAREN")
            
            # Pode ser catch(Exception e) ou catch(e) genérico
            exception_type = None
            exception_name = None
            
            first_token = self.eat("ID")[1]
            if self.current_token() and self.current_token()[0] == "ID":
                # catch(ExceptionType varName)
                exception_type = first_token
                exception_name = self.eat("ID")[1]
            else:
                # catch(varName) - catch genérico
                exception_name = first_token
            
            self.eat("RPAREN")
            catch_block = self.block()
            
            catch_blocks.append(CatchBlock(exception_type, exception_name, catch_block))
        
        finally_block = None
        if self.current_token() and self.current_token()[1] == "finally":
            self.eat("KEYWORD")  # finally
            finally_block = FinallyBlock(self.block())
        
        if not catch_blocks and not finally_block:
            raise SyntaxError("try statement deve ter pelo menos um bloco catch ou finally")
        
        return TryStatement(try_block, catch_blocks, finally_block)
    
    def throw_statement(self):
        """Parse throw statement"""
        self.eat("KEYWORD")  # throw
        expression = self.expression()
        self.eat("SEMICOLON")
        return ThrowStatement(expression)
    
    def import_statement(self):
        """Parse import statement: import module; import module as alias; from module import item1, item2;"""
        self.eat("KEYWORD")  # import
        
        # Verifica se é 'from module import ...'
        if self.current_token() and self.current_token()[1] == "from":
            return self.from_import_statement()
        
        # import module ou import module as alias
        module_name = self.eat("ID")[1]  # Nome do módulo
        
        alias = None
        if self.current_token() and self.current_token()[1] == "as":
            self.eat("KEYWORD")  # as
            alias = self.eat("ID")[1]
        
        self.eat("SEMICOLON")
        return ImportStatement(module_name, None, alias)
    
    def from_import_statement(self):
        """Parse from module import item1, item2"""
        self.eat("KEYWORD")  # from
        module_name = self.eat("ID")[1]
        self.eat("KEYWORD")  # import
        
        imported_items = []
        
        # import item1, item2, ...
        while True:
            item_name = self.eat("ID")[1]
            imported_items.append(item_name)
            
            if self.current_token() and self.current_token()[0] == "COMMA":
                self.eat("COMMA")
            else:
                break
        
        self.eat("SEMICOLON")
        return ImportStatement(module_name, imported_items, None)
    
    def export_statement(self):
        """Parse export statement: export {func1, Class1, var1}; ou export let x = 5;"""
        self.eat("KEYWORD")  # export
        
        exported_items = []
        declaration = None
        
        # export { item1, item2, ... }
        if self.current_token() and self.current_token()[0] == "LBRACE":
            self.eat("LBRACE")
            
            while self.current_token() and self.current_token()[0] != "RBRACE":
                item_name = self.eat("ID")[1]
                exported_items.append(item_name)
                
                if self.current_token() and self.current_token()[0] == "COMMA":
                    self.eat("COMMA")
                elif self.current_token() and self.current_token()[0] != "RBRACE":
                    raise SyntaxError("Esperado ',' ou '}' na lista de exports")
            
            self.eat("RBRACE")
            self.eat("SEMICOLON")
        elif self.current_token() and self.current_token()[0] == "KEYWORD":
            # export declaration (let, const, met, class)
            token = self.current_token()
            if token[1] == "let":
                declaration = self.let_declaration()
            elif token[1] == "const":
                declaration = self.const_declaration()
            elif token[1] == "met":
                declaration = self.function_def()
            elif token[1] == "class":
                declaration = self.class_def()
            else:
                raise SyntaxError(f"Export não suportado para declaração: {token[1]}")
        else:
            # export single_item
            item_name = self.eat("ID")[1]
            exported_items.append(item_name)
            self.eat("SEMICOLON")
        
        return ExportStatement(exported_items, declaration)
    
    def module_declaration(self):
        """Parse module declaration: module MyModule { ... }"""
        self.eat("KEYWORD")  # module
        module_name = self.eat("ID")[1]
        self.eat("LBRACE")
        
        # Parse corpo do módulo
        body = []
        while self.current_token() and self.current_token()[0] != "RBRACE":
            body.append(self.statement())
        
        self.eat("RBRACE")
        return ModuleDeclaration(module_name, body)

    def class_member(self):
        # Membro da classe: propriedade, método ou construtor
        visibility = 'public'  # Padrão
        is_static = False
        is_abstract = False
        
        # Verifica modificadores de visibilidade e static
        token = self.current_token()
        if token and token[0] == "KEYWORD":
            if token[1] in ["public", "private", "protected"]:
                visibility = self.eat("KEYWORD")[1]
                token = self.current_token()
            
            if token and token[1] == "static":
                is_static = True
                self.eat("KEYWORD")  # static
                token = self.current_token()
            
            if token and token[1] == "abstract":
                is_abstract = True
                self.eat("KEYWORD")  # abstract
                token = self.current_token()
        
        # Construtor: constructor(params) { body }
        if token and token[1] == "constructor":
            self.eat("KEYWORD")  # constructor
            self.eat("LPAREN")
            
            params = []
            while self.current_token() and self.current_token()[0] != "RPAREN":
                params.append(self.eat("ID")[1])
                if self.current_token() and self.current_token()[0] == "COMMA":
                    self.eat("COMMA")
                elif self.current_token() and self.current_token()[0] != "RPAREN":
                    raise SyntaxError("Esperado ',' ou ')' na lista de parâmetros do construtor")
            
            self.eat("RPAREN")
            body = self.block()
            
            return ConstructorDef(params, body, visibility)
        
        # Método: [tipo] met nome(params) { body }
        elif token and token[1] == "met":
            self.eat("KEYWORD")  # met
            method_name = self.eat("ID")[1]
            self.eat("LPAREN")
            
            params = []
            while self.current_token() and self.current_token()[0] != "RPAREN":
                params.append(self.eat("ID")[1])
                if self.current_token() and self.current_token()[0] == "COMMA":
                    self.eat("COMMA")
                elif self.current_token() and self.current_token()[0] != "RPAREN":
                    raise SyntaxError("Esperado ',' ou ')' na lista de parâmetros")
            
            self.eat("RPAREN")
            
            # Método abstrato não tem corpo
            if is_abstract:
                self.eat("SEMICOLON")
                body = None
            else:
                body = self.block()
            
            return MethodDef(method_name, params, body, visibility, is_static, is_abstract, None)
        
        # Propriedade: [tipo] nome [= valor];
        else:
            var_type = None
            if token and token[0] == "TYPE":
                var_type = self.eat("TYPE")[1]
            
            name = self.eat("ID")[1]
            value = None
            
            if self.current_token() and self.current_token()[0] == "EQ":
                self.eat("EQ")
                value = self.expression()
            
            self.eat("SEMICOLON")
            
            return PropertyDef(name, value, var_type, visibility, is_static)

def parse(tokens):
    parser = Parser(tokens)
    return parser.parse()
