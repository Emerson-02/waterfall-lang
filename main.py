# main.py
from lexer import tokenize
from parser import parse
from interpreter import interpret

def main(script_file=None):
    try:
        if script_file is None:
            script_file = "examples/basics/hello.wt"
        
        with open(script_file, encoding="utf-8") as f:
            code = f.read()
        tokens = list(tokenize(code))
        ast = parse(tokens)
        interpret(ast)
    except Exception as e:
        print(f"Erro: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
