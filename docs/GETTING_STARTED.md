# Getting Started with Waterfall

## 📦 Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)

### Step 1: Clone the Repository
```bash
git clone https://github.com/Emerson-02/waterfall-lang.git
cd waterfall-lang
```

### Step 2: Install Dependencies
```bash
pip install pygame
```

### Step 3: Add to PATH (Optional)

**Windows:**
```powershell
.\add_waterfall_to_path.ps1
```

**Linux/Mac:**
```bash
echo 'export PATH="$PATH:/path/to/waterfall-lang"' >> ~/.bashrc
source ~/.bashrc
```

## 🚀 Running Your First Program

### Create a file: `hello.wt`
```waterfall
print("Hello, Waterfall! 🌊");
```

### Run it:
```bash
waterfall hello.wt
```

Or if added to PATH:
```bash
waterfall hello.wt
```

## 📚 Quick Tutorial

### 1. Variables and Data Types
```waterfall
// Numbers
let age = 25;
let pi = 3.14159;

// Strings
let name = "Waterfall";
let message = "Hello, " + name;

// Booleans
let isActive = true;
let isDone = false;

// Arrays
let numbers = [1, 2, 3, 4, 5];
let mixed = [1, "two", true, null];

// Dictionaries
let person = {
    "name": "Alice",
    "age": 30,
    "city": "New York"
};

// Constants
const MAX_SCORE = 100;
```

### 2. Control Flow
```waterfall
// If-Else
let score = 85;
if (score >= 90) {
    print("Grade: A");
} else if (score >= 80) {
    print("Grade: B");
} else {
    print("Grade: C");
}

// Ternary Operator
let status = age >= 18 ? "Adult" : "Minor";

// Loops
for (let i = 0; i < 5; i = i + 1) {
    print("Count:", i);
}

let items = ["apple", "banana", "orange"];
foreach (item in items) {
    print("Item:", item);
}
```

### 3. Functions
```waterfall
// Regular function
func greet(name) {
    return "Hello, " + name + "!";
}

let message = greet("World");
print(message);

// Lambda function
let square = lambda x: x * x;
print("5 squared is:", square(5));

// Arrow function
let double = (x) => x * 2;
print("10 doubled is:", double(10));
```

### 4. Object-Oriented Programming
```waterfall
class Animal {
    constructor(name, sound) {
        this.name = name;
        this.sound = sound;
    }
    
    speak() {
        return this.name + " says " + this.sound;
    }
}

class Dog extends Animal {
    constructor(name) {
        super(name, "Woof!");
    }
    
    wagTail() {
        return this.name + " wags tail";
    }
}

let dog = Dog("Buddy");
print(dog.speak());       // Buddy says Woof!
print(dog.wagTail());     // Buddy wags tail
```

### 5. Advanced Features

#### List Comprehensions
```waterfall
let numbers = [1, 2, 3, 4, 5];

// Get squares
let squares = [x * x for x in numbers];
print(squares);  // [1, 4, 9, 16, 25]

// Filter evens
let evens = [x for x in numbers where x % 2 == 0];
print(evens);  // [2, 4]
```

#### Exception Handling
```waterfall
try {
    let result = 10 / 0;
} catch (error) {
    print("Error caught:", error);
} finally {
    print("Cleanup complete");
}
```

### 6. Graphics and Games
```waterfall
// Create a simple game window
createWindow(800, 600, "My Game");
setBackgroundColor(0, 0, 0);

// Create a sprite
let player = createSprite(400, 300, 50, 50, [255, 0, 0]);

// Game loop
let running = true;
while (running) {
    clearScreen();
    
    // Handle input
    if (isKeyPressed("UP")) {
        moveSprite(player, 0, -5);
    }
    if (isKeyPressed("DOWN")) {
        moveSprite(player, 0, 5);
    }
    
    // Draw
    drawSprite(player);
    updateScreen();
    
    // Check for quit
    if (shouldQuit()) {
        running = false;
    }
}

closeWindow();
```

## 📖 Next Steps

1. **Explore Examples**: Check out the `examples/` folder for more code samples
2. **Read Documentation**: See `docs/` for detailed technical documentation
3. **Build a Game**: Try creating a simple game using the built-in graphics engine
4. **Learn Advanced Features**: Dive into OOP, lambdas, and list comprehensions

## 🆘 Getting Help

- Read the [Language Features](LANGUAGE_FEATURES.md) documentation
- Check [examples/basics/](../examples/basics/) for simple examples
- Look at [examples/games/](../examples/games/) for game development examples

## 💡 Tips

- File extension: `.wt` (Waterfall)
- Comments: `//` for single line, `/* */` for multi-line
- Semicolons are required at the end of statements
- Indentation is recommended but not enforced
- Case-sensitive language

## 🎮 Example Projects

Try building these projects to learn Waterfall:

1. **Calculator**: Practice functions and operators
2. **Todo List**: Learn arrays and control flow
3. **Snake Game**: Master the graphics engine
4. **RPG Adventure**: Combine OOP, save system, and graphics

Happy coding with Waterfall! 🌊
