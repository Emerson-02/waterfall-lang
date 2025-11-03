# 🚨 Documentação Completa - Sistema de Exceções Waterfall

## 🎯 Índice
1. [Visão Geral](#visão-geral)
2. [Sintaxe Try-Catch-Finally](#sintaxe-try-catch-finally)
3. [Tipos de Exceções](#tipos-de-exceções)
4. [Lançamento de Exceções](#lançamento-de-exceções)
5. [Múltiplos Catches](#múltiplos-catches)
6. [Integração com OOP](#integração-com-oop)
7. [Exemplos Práticos](#exemplos-práticos)

## 🌟 Visão Geral

Waterfall agora possui um sistema completo de tratamento de exceções similar ao Java/C#:

- ✅ **Try-Catch-Finally** para captura e tratamento
- ✅ **Throw** para lançamento personalizado
- ✅ **Exceções Tipadas** (DivisionByZeroError, IndexError, etc.)
- ✅ **Múltiplos Catches** por tipo de exceção
- ✅ **Integração Completa** com OOP e funções
- ✅ **Finally** sempre executa (cleanup)

## 🎪 Sintaxe Try-Catch-Finally

### Estrutura Básica
```waterfall
try {
    // código que pode gerar exceção
} catch (e) {
    // tratamento da exceção
} finally {
    // código que sempre executa
}
```

### Exemplo Completo
```waterfall
try {
    let resultado = 10 / 0;
} catch (e) {
    print("Erro: " + e.type + " - " + e.message);
} finally {
    print("Limpeza sempre executada");
}
```

## 🔍 Tipos de Exceções

### Exceções Built-in

| Tipo | Descrição | Quando Ocorre |
|------|-----------|---------------|
| `DivisionByZeroError` | Divisão por zero | `a / 0` |
| `IndexError` | Índice inválido | `array[999]` |
| `RuntimeError` | Erro geral | Problemas diversos |
| `CustomError` | Personalizada | Definida pelo usuário |

### Exemplos por Tipo

#### DivisionByZeroError
```waterfall
try {
    let resultado = 15 / 0;
} catch (e) {
    // e.type = "DivisionByZeroError"
    // e.message = "Divisão por zero não é permitida"
}
```

#### IndexError
```waterfall
try {
    let arr = [1, 2, 3];
    let valor = arr[10];  // Fora do range
} catch (e) {
    // e.type = "IndexError"
    // e.message = "Índice 10 fora do range do array (tamanho: 3)"
}
```

## 🚀 Lançamento de Exceções

### Throw com String
```waterfall
try {
    throw "Algo deu errado!";
} catch (e) {
    // e.type = "RuntimeError"
    // e.message = "Algo deu errado!"
}
```

### Throw com Objeto Personalizado
```waterfall
try {
    let erro = {
        "type": "ValidationError",
        "message": "Dados inválidos fornecidos"
    };
    throw erro;
} catch (e) {
    // e.type = "ValidationError"
    // e.message = "Dados inválidos fornecidos"
}
```

### Throw em Funções
```waterfall
met validarIdade(idade) {
    if (idade < 0) {
        throw "Idade não pode ser negativa";
    }
    if (idade > 150) {
        throw {
            "type": "ValidationError",
            "message": "Idade muito alta: " + str(idade)
        };
    }
    return true;
}

try {
    validarIdade(-5);
} catch (e) {
    print("Validação falhou: " + e.message);
}
```

## 🎭 Múltiplos Catches

### Catch por Tipo Específico
```waterfall
try {
    // código que pode gerar diferentes tipos de erro
    let arr = [1, 2, 3];
    let valor = arr[10];
} catch (IndexError e) {
    print("Erro de índice: " + e.message);
} catch (RuntimeError e) {
    print("Erro de runtime: " + e.message);
} catch (e) {
    print("Erro genérico: " + e.type + " - " + e.message);
}
```

### Catch Específico + Catch Genérico
```waterfall
try {
    let resultado = operacaoPerigosa();
} catch (DivisionByZeroError e) {
    print("Problema matemático: " + e.message);
} catch (IndexError e) {
    print("Problema de acesso: " + e.message);
} catch (e) {
    print("Erro não esperado: " + e.type);
}
```

## 🏗️ Integração com OOP

### Exceções em Classes
```waterfall
class BankAccount {
    private var saldo;
    
    constructor(saldoInicial) {
        this.saldo = saldoInicial;
    }
    
    public met sacar(valor) {
        if (valor <= 0) {
            throw {
                "type": "InvalidAmountError",
                "message": "Valor deve ser positivo"
            };
        }
        
        if (valor > this.saldo) {
            throw {
                "type": "InsufficientFundsError", 
                "message": "Saldo insuficiente: " + str(this.saldo)
            };
        }
        
        this.saldo = this.saldo - valor;
        return this.saldo;
    }
}

let conta = new BankAccount(100);

try {
    conta.sacar(150);
} catch (InsufficientFundsError e) {
    print("Erro bancário: " + e.message);
} catch (e) {
    print("Erro geral: " + e.message);
}
```

### Hierarquia de Exceções com Classes
```waterfall
class ExceptionBase {
    public var type;
    public var message;
    
    constructor(type, message) {
        this.type = type;
        this.message = message;
    }
}

class ValidationException : ExceptionBase {
    constructor(message) {
        super("ValidationException", message);
    }
}

met validarEmail(email) {
    if (!email.contains("@")) {
        let exc = new ValidationException("Email deve conter @");
        throw {"type": exc.type, "message": exc.message};
    }
}
```

## 🎯 Padrões de Uso

### 1. Validação de Entrada
```waterfall
met processarDados(dados) {
    try {
        if (dados == null) {
            throw "Dados não podem ser null";
        }
        
        // Processamento...
        return "Sucesso";
        
    } catch (e) {
        print("Falha no processamento: " + e.message);
        return "Erro";
    } finally {
        print("Processamento finalizado");
    }
}
```

### 2. Gerenciamento de Recursos
```waterfall
met lerArquivo(nome) {
    try {
        // Simulação de abertura de arquivo
        if (nome == "") {
            throw "Nome do arquivo vazio";
        }
        
        print("Arquivo " + nome + " lido com sucesso");
        return "conteúdo";
        
    } catch (e) {
        print("Erro ao ler arquivo: " + e.message);
        return null;
        
    } finally {
        print("Fechando recursos do arquivo");
    }
}
```

### 3. Cadeia de Exceções
```waterfall
met operacaoCompleta() {
    try {
        operacaoIntermediaria();
    } catch (e) {
        throw {
            "type": "ComplexOperationError",
            "message": "Falha na operação completa: " + e.message
        };
    }
}

met operacaoIntermediaria() {
    try {
        let arr = [1, 2];
        return arr[5];  // IndexError
    } catch (e) {
        throw {
            "type": "IntermediateError", 
            "message": "Erro intermediário: " + e.message
        };
    }
}

try {
    operacaoCompleta();
} catch (e) {
    print("Erro final: " + e.type + " - " + e.message);
}
```

## ⚡ Finally Sempre Executa

```waterfall
met exemploFinally() {
    try {
        print("1. Executando try");
        return "resultado";  // Mesmo com return, finally executa
    } finally {
        print("2. Executando finally");
    }
    print("3. Esta linha nunca executa");
}

let resultado = exemploFinally();
// Saída:
// 1. Executando try
// 2. Executando finally
```

## 🚨 Boas Práticas

### ✅ Recomendado
```waterfall
// 1. Catch específico antes de genérico
try {
    operacao();
} catch (IndexError e) {
    // Trata erro específico
} catch (e) {
    // Trata outros erros
}

// 2. Finally para limpeza
try {
    abrirRecurso();
} finally {
    fecharRecurso();
}

// 3. Mensagens descritivas
throw {
    "type": "UserError",
    "message": "Usuário " + nome + " não encontrado no sistema"
};
```

### ❌ Evitar
```waterfall
// 1. Catch vazio (oculta problemas)
try {
    operacao();
} catch (e) {
    // Sem tratamento - RUIM!
}

// 2. Catch muito genérico sem logging
try {
    operacao();
} catch (e) {
    return null;  // Perde informação do erro
}
```

## 🎉 Exemplo Completo - Sistema de Login

```waterfall
class UserService {
    private var usuarios;
    
    constructor() {
        this.usuarios = [
            {"nome": "admin", "senha": "123456"},
            {"nome": "user", "senha": "password"}
        ];
    }
    
    public met login(nome, senha) {
        try {
            this.validarEntrada(nome, senha);
            let usuario = this.buscarUsuario(nome);
            this.validarSenha(usuario, senha);
            return {"sucesso": true, "usuario": usuario};
            
        } catch (e) {
            return {"sucesso": false, "erro": e.message};
        }
    }
    
    private met validarEntrada(nome, senha) {
        if (nome == "" || nome == null) {
            throw {
                "type": "ValidationError",
                "message": "Nome de usuário é obrigatório"
            };
        }
        
        if (senha == "" || senha == null) {
            throw {
                "type": "ValidationError", 
                "message": "Senha é obrigatória"
            };
        }
    }
    
    private met buscarUsuario(nome) {
        foreach usuario in this.usuarios {
            if (usuario.nome == nome) {
                return usuario;
            }
        }
        
        throw {
            "type": "UserNotFoundError",
            "message": "Usuário '" + nome + "' não encontrado"
        };
    }
    
    private met validarSenha(usuario, senha) {
        if (usuario.senha != senha) {
            throw {
                "type": "AuthenticationError",
                "message": "Senha incorreta para usuário '" + usuario.nome + "'"
            };
        }
    }
}

// Teste do sistema
let service = new UserService();

// Teste 1: Login bem-sucedido
try {
    let resultado = service.login("admin", "123456");
    if (resultado.sucesso) {
        print("✅ Login realizado com sucesso!");
    } else {
        print("❌ Falha no login: " + resultado.erro);
    }
} catch (e) {
    print("❌ Erro inesperado: " + e.message);
}

// Teste 2: Senha incorreta
try {
    let resultado = service.login("admin", "senha_errada");
    if (resultado.sucesso) {
        print("✅ Login realizado com sucesso!");
    } else {
        print("❌ Falha no login: " + resultado.erro);
    }
} catch (e) {
    print("❌ Erro inesperado: " + e.message);
}

// Teste 3: Usuário não encontrado
try {
    let resultado = service.login("usuario_inexistente", "123");
    if (resultado.sucesso) {
        print("✅ Login realizado com sucesso!");
    } else {
        print("❌ Falha no login: " + resultado.erro);
    }
} catch (e) {
    print("❌ Erro inesperado: " + e.message);
}
```

## 🎯 Resumo dos Recursos

### ✅ Implementado
- [x] Try-catch-finally com sintaxe padrão
- [x] Throw para lançar exceções personalizadas
- [x] Exceções tipadas (DivisionByZeroError, IndexError, etc.)
- [x] Múltiplos catches por tipo específico
- [x] Objeto de exceção com .type e .message
- [x] Integração completa com OOP
- [x] Finally sempre executa para cleanup
- [x] Propagação de exceções através de calls
- [x] Exceções personalizadas com objetos

### 🚀 Benefícios Implementados
- 🛡️ **Robustez**: Tratamento adequado de erros
- 🔍 **Debuggabilidade**: Mensagens claras e tipadas
- 📚 **Flexibilidade**: Múltiplos padrões de catch
- 🏗️ **Integração**: Funciona com toda a linguagem
- ⚡ **Performance**: Finally otimizado

---

## 🎉 Conclusão

**O sistema de exceções Waterfall está COMPLETO e FUNCIONAL!**

Com try-catch-finally, throw personalizado, exceções tipadas e integração total com OOP, Waterfall agora possui um dos sistemas de tratamento de erros mais robustos e flexíveis disponíveis!

🏆 **Waterfall = Linguagem Profissional para Desenvolvimento Enterprise!** 🎯
