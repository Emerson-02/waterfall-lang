# Waterfall Language Features

## 📋 Complete Feature List

### Basic Data Types
- **Numbers**: Integers and floats
- **Strings**: With escape sequences support
- **Booleans**: `true` and `false`
- **Arrays**: Dynamic lists `[1, 2, 3]`
- **Dictionaries**: Key-value pairs `{"key": "value"}`
- **Tuples**: Immutable sequences `(1, 2, 3)`
- **null**: Null value representation

### Variables and Constants
```waterfall
let x = 10;              // Mutable variable
const PI = 3.14159;      // Immutable constant
var name = "Waterfall";  // Alternative syntax
```

### Operators

#### Arithmetic
- `+` Addition
- `-` Subtraction
- `*` Multiplication
- `/` Division
- `%` Modulo
- `**` Exponentiation (planned)

#### Comparison
- `==` Equality
- `!=` Inequality
- `<` Less than
- `>` Greater than
- `<=` Less than or equal
- `>=` Greater than or equal

#### Logical
- `&&` AND
- `||` OR
- `!` NOT

#### Ternary
```waterfall
result = condition ? value_if_true : value_if_false;
```

### Control Flow

#### If-Else
```waterfall
if (condition) {
    // code
} else if (other_condition) {
    // code
} else {
    // code
}
```

#### Switch-Case
```waterfall
switch (value) {
    case 1:
        // code
        break;
    case 2:
        // code
        break;
    default:
        // code
}
```

#### Loops

**For Loop:**
```waterfall
for (let i = 0; i < 10; i = i + 1) {
    // code
}
```

**While Loop:**
```waterfall
while (condition) {
    // code
}
```

**Do-While Loop:**
```waterfall
do {
    // code
} while (condition);
```

**Foreach Loop:**
```waterfall
foreach (item in collection) {
    // code
}
```

### Functions

#### Regular Functions
```waterfall
func greet(name) {
    return "Hello, " + name;
}
```

#### Lambda Functions
```waterfall
square = lambda x: x * x;
sum = lambda a, b: a + b;
```

#### Arrow Functions
```waterfall
double = (x) => x * 2;
```

### Advanced Features

#### List Comprehensions
```waterfall
// Basic
squares = [x * x for x in numbers];

// With condition
evens = [x for x in numbers where x % 2 == 0];

// Nested
matrix = [[i * j for j in range(3)] for i in range(3)];
```

#### Object-Oriented Programming

**Classes:**
```waterfall
class Person {
    constructor(name, age) {
        this.name = name;
        this.age = age;
    }
    
    greet() {
        return "Hello, I'm " + this.name;
    }
}
```

**Inheritance:**
```waterfall
class Student extends Person {
    constructor(name, age, grade) {
        super(name, age);
        this.grade = grade;
    }
}
```

**Properties:**
```waterfall
class Circle {
    constructor(radius) {
        this._radius = radius;
    }
    
    get area() {
        return 3.14159 * this._radius * this._radius;
    }
    
    set radius(value) {
        this._radius = value;
    }
}
```

#### Exception Handling

**Try-Catch-Finally:**
```waterfall
try {
    // risky code
} catch (error) {
    print("Error:", error);
} finally {
    // cleanup code
}
```

**Throw:**
```waterfall
throw "Custom error message";
```

#### Modules

**Export:**
```waterfall
export func calculate(x) {
    return x * 2;
}

export class Calculator {
    // class definition
}
```

**Import:**
```waterfall
import { calculate, Calculator } from "math_utils";
```

### Graphics Engine

#### Window Management
```waterfall
createWindow(800, 600, "Game Title");
setBackgroundColor(0, 0, 0);
```

#### Sprites
```waterfall
sprite = createSprite(x, y, width, height, color);
moveSprite(sprite, dx, dy);
drawSprite(sprite);
```

#### Shapes
```waterfall
drawRect(x, y, width, height, color);
drawCircle(x, y, radius, color);
drawLine(x1, y1, x2, y2, color);
```

#### Text
```waterfall
drawText("Hello", x, y, size, color);
```

#### Input
```waterfall
if (isKeyPressed("UP")) {
    // handle input
}
```

### Cryptography & Save System

#### Save/Load with Encryption
```waterfall
saveEncrypted("player_data", data, "my_secret_key");
loaded = loadEncrypted("player_data", "my_secret_key");
```

#### Regular Save/Load
```waterfall
saveData("game_state", data);
loaded = loadData("game_state");
```

### Built-in Functions

#### I/O
- `print(...)` - Output to console
- `input(prompt)` - Get user input

#### Type Conversion
- `int(value)` - Convert to integer
- `float(value)` - Convert to float
- `str(value)` - Convert to string
- `bool(value)` - Convert to boolean

#### Collections
- `len(collection)` - Get length
- `push(array, item)` - Add to array
- `pop(array)` - Remove last item
- `keys(dict)` - Get dictionary keys
- `values(dict)` - Get dictionary values

#### String Operations
- `upper(str)` - Convert to uppercase
- `lower(str)` - Convert to lowercase
- `split(str, delimiter)` - Split string
- `join(array, separator)` - Join array

#### Math
- `abs(n)` - Absolute value
- `sqrt(n)` - Square root
- `pow(base, exp)` - Power
- `random()` - Random number [0, 1)

#### Utility
- `type(value)` - Get type name
- `range(start, stop, step)` - Generate range
- `sleep(seconds)` - Pause execution

## 🎯 Language Characteristics

### Memory Management
- Automatic garbage collection
- Reference counting for objects
- Efficient closure handling

### Type System
- Dynamic typing
- Runtime type checking
- Type coercion for arithmetic operations

### Scoping
- Lexical scoping
- Block scope for variables
- Closure support for lambdas and nested functions

### Performance
- Interpreted execution
- AST-based evaluation
- Optimized for rapid prototyping

## 📈 Comparison with Python/C#

| Feature | Waterfall | Python | C# |
|---------|-----------|--------|-----|
| Lambda Functions | ✅ | ✅ | ✅ |
| List Comprehensions | ✅ | ✅ | ✅ (LINQ) |
| OOP | ✅ | ✅ | ✅ |
| Exception Handling | ✅ | ✅ | ✅ |
| Graphics Built-in | ✅ | ❌ | ❌ |
| Game Dev Focus | ✅ | ❌ | ❌ |
| Cryptography Built-in | ✅ | ❌ | ❌ |
| Type Hints | ❌ | ✅ | ✅ |
| Async/Await | ❌ | ✅ | ✅ |
| Decorators | ❌ | ✅ | ✅ |
| Generics | ❌ | ✅ | ✅ |

**Current Feature Parity: ~85%** with focus on game development and rapid prototyping.
