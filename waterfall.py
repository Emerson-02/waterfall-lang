#!/usr/bin/env python3
# waterfall.py - Launcher para a linguagem Waterfall

import sys
import os
from main import main

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: waterfall <arquivo.wt>")
        print("Exemplo: waterfall scripts/exemplo.wt")
        sys.exit(1)
    
    script_file = sys.argv[1]
    if not os.path.exists(script_file):
        print(f"Erro: Arquivo '{script_file}' não encontrado")
        sys.exit(1)
    
    # Chama a função main com o arquivo
    main(script_file)
