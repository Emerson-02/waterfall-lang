# lexer.py
# Analisador léxico para Waterfall
import re

def remove_comments(code):
    """Remove comentários do código antes da tokenização"""
    # Remove comentários de linha única //
    code = re.sub(r'//(?!b)(?!f).*', '', code)
    
    # Remove comentários de linha única com #
    code = re.sub(r'#.*', '', code)
    
    # Remove comentários multilinhas //b ... //f
    code = re.sub(r'//b.*?//f', '', code, flags=re.DOTALL)
    
    return code

TOKEN_SPEC = [
    ("FLOAT",    r"\d+\.\d+"),
    ("NUMBER",   r"\d+"),
    ("ID",       r"[a-zA-Z_]\w*"),
    ("STRING",   r'".*?"'),
    ("LBRACE",   r"\{"),
    ("RBRACE",   r"\}"),
    ("LBRACKET", r"\["),
    ("RBRACKET", r"\]"),
    ("LPAREN",   r"\("),
    ("RPAREN",   r"\)"),
    ("DOT",      r"\."),
    ("COMMA",    r","),
    ("SEMICOLON", r";"),
    ("COLON",    r":"),
    ("QUESTION", r"\?"),      # Para operador ternário
    ("ARROW",    r"=>"),      # Para variáveis ponteiro
    ("AND",      r"&&"),
    ("OR",       r"\|\|"),
    ("EQ_EQ",    r"=="),
    ("NE",       r"!="),
    ("LE",       r"<="),
    ("GE",       r">="),
    ("INCREMENT", r"\+\+"),
    ("DECREMENT", r"--"),
    ("NOT",      r"!"),
    ("EQ",       r"="),
    ("LT",       r"<"),
    ("GT",       r">"),
    ("PLUS",     r"\+"),
    ("MINUS",    r"-"),
    ("MULT",     r"\*"),
    ("DIV",      r"/"),
    ("MOD",      r"%"),
    ("SKIP",     r"[ \t]+"),
    ("NEWLINE",  r"\n"),
    ("MISMATCH", r".")
]

# Palavras-chave reservadas
KEYWORDS = {"int", "float", "string", "bool", "let", "var", "if", "else", "for", "while", "met", "return", "true", "false", "break", "continue", "switch", "case", "default", "const", "foreach", "in", "class", "constructor", "this", "super", "extends", "static", "private", "public", "protected", "abstract", "interface", "implements", "new", "instanceof", "try", "catch", "finally", "throw", "throws", "import", "export", "from", "as", "module", "where", "lambda"}

tok_regex = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in TOKEN_SPEC)

def tokenize(code):
    # Remove comentários primeiro
    code = remove_comments(code)
    
    for mo in re.finditer(tok_regex, code):
        kind = mo.lastgroup
        value = mo.group()
        if kind == "SKIP" or kind == "NEWLINE":
            continue
        elif kind == "MISMATCH":
            raise RuntimeError(f'Token inesperado: {value}')
        elif kind == "ID" and value in {"int", "float", "string", "bool", "var"}:
            yield ("TYPE", value)
        elif kind == "ID" and value in KEYWORDS:
            if value in {"true", "false"}:
                yield ("BOOL", value)
            else:
                yield ("KEYWORD", value)
        else:
            yield (kind, value)
