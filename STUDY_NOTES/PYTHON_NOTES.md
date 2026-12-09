# Advanced Python — Complete Study Notes for SDET and AI Reliability Engineering

## PART 1: PYTHON FUNDAMENTALS

### 1. Python data types

Python has several built-in data types.

| Type | Example | Mutable? |
|---|---|---|
| int | `10` | No |
| float | `10.5` | No |
| str | `"Python"` | No |
| bool | `True` | No |
| list | `[1, 2, 3]` | Yes |
| tuple | `(1, 2, 3)` | No |
| set | `{1, 2, 3}` | Yes |
| dict | `{"name": "Rahul"}` | Yes |

Mutable means an object can be changed after creation.

### 2. Mutable vs immutable

Mutable example:

```python
numbers = [1, 2, 3]

numbers.append(4)

print(numbers)
```

Output:

```text
[1, 2, 3, 4]
```

Immutable example:

```python
name = "Python"

name = name + " Programming"

print(name)
```

Output:

```text
Python Programming
```

The original string was not modified. A new string was created and assigned to `name`.

### 3. List vs tuple

| List | Tuple |
|---|---|
| Mutable | Immutable |
| Uses `[]` | Uses `()` |
| Supports item modification | Does not support item assignment |
| Suitable for changing collections | Suitable for fixed collections |

Example:

```python
users = ["Rahul", "Amit"]
users.append("John")

coordinates = (10, 20)
```

### 4. Dictionary

A dictionary stores key-value pairs.

```python
user = {
    "id": 101,
    "name": "Rahul",
    "email": "rahul@example.com"
}

print(user["name"])
```

Output:

```text
Rahul
```

Useful methods:

```python
user.get("name")
user.keys()
user.values()
user.items()
user.update({"name": "Amit"})
user.pop("email")
```

Prefer `get()` when a key might be missing and you want to avoid a `KeyError`.

## PART 2: FUNCTIONS

### 5. Defining functions

```python
def add(a, b):
    return a + b

result = add(10, 20)

print(result)
```

Output:

```text
30
```

A function is a reusable block of code.

### 6. Parameters and arguments

```python
def greet(name):
    print(f"Hello {name}")

greet("Rahul")
```

- `name` is a parameter.
- `"Rahul"` is an argument.

### 7. Default arguments

```python
def create_user(name, role="tester"):
    return {
        "name": name,
        "role": role
    }

print(create_user("Rahul"))
```

Output:

```text
{'name': 'Rahul', 'role': 'tester'}
```

Important: Avoid mutable default arguments.

Incorrect:

```python
def add_user(user, users=[]):
    users.append(user)
    return users
```

The same list can be reused across function calls.

Correct:

```python
def add_user(user, users=None):

    if users is None:
        users = []

    users.append(user)

    return users
```

### 8. *args

`*args` allows a function to accept multiple positional arguments.

```python
def add_numbers(*args):
    return sum(args)

print(add_numbers(10, 20, 30))
```

Output:

```text
60
```

### 9. **kwargs

`**kwargs` allows a function to accept multiple keyword arguments.

```python
def create_config(**kwargs):
    return kwargs

config = create_config(
    host="localhost",
    port=8000,
    timeout=10
)

print(config)
```

Output:

```text
{'host': 'localhost', 'port': 8000, 'timeout': 10}
```

### 10. Combining arguments

```python
def api_request(method, endpoint, *args, **kwargs):
    print(method)
    print(endpoint)
    print(args)
    print(kwargs)

api_request(
    "GET",
    "/users",
    10,
    timeout=5,
    verify=True
)
```

This pattern is useful when building reusable wrappers and decorators.

## PART 3: LAMBDA AND FUNCTIONAL PROGRAMMING

### 11. Lambda functions

A lambda is a small anonymous function.

```python
square = lambda x: x * x

print(square(5))
```

Output:

```text
25
```

Equivalent normal function:

```python
def square(x):
    return x * x
```

Use lambda for short expressions, not complicated logic.

### 12. map()

`map()` applies a function to every item in an iterable.

```python
numbers = [1, 2, 3, 4]

result = list(map(lambda x: x * 2, numbers))

print(result)
```

Output:

```text
[2, 4, 6, 8]
```

### 13. filter()

`filter()` selects items based on a condition.

```python
numbers = [1, 2, 3, 4, 5, 6]

result = list(filter(lambda x: x % 2 == 0, numbers))

print(result)
```

Output:

```text
[2, 4, 6]
```

### 14. List comprehension

List comprehensions provide a concise way to create lists.

```python
numbers = [1, 2, 3, 4, 5]

squares = [x * x for x in numbers]

print(squares)
```

Output:

```text
[1, 4, 9, 16, 25]
```

With a condition:

```python
even_numbers = [x for x in numbers if x % 2 == 0]
```

## PART 4: CLOSURES

### 15. What is a closure?

A closure is an inner function that remembers variables from its enclosing function even after the enclosing function has finished executing.

Example:

```python
def outer():

    message = "Hello"

    def inner():
        print(message)

    return inner


function = outer()

function()
```

Output:

```text
Hello
```

The inner function retains access to `message`.

### 16. Why are closures useful?

Closures are useful for:
- Decorators.
- Function factories.
- Maintaining small pieces of state.
- Configurable functions.

### 17. Late binding in closures

Consider:

```python
functions = []

for i in range(3):
    functions.append(lambda: i)

print([function() for function in functions])
```

Output:

```text
[2, 2, 2]
```

Why?

The lambda functions look up `i` when they execute, not when they are created.

Correct version:

```python
functions = []

for i in range(3):
    functions.append(lambda i=i: i)

print([function() for function in functions])
```

Output:

```text
[0, 1, 2]
```

The default argument captures the current value of `i` when the lambda is created.

## PART 5: DECORATORS

### 18. What is a decorator?

A decorator is a function that wraps another function to extend or modify its behavior without changing the original function's source code.

Example:

```python
def my_decorator(func):

    def wrapper():
        print("Before function")
        func()
        print("After function")

    return wrapper


@my_decorator
def greet():
    print("Hello")


greet()
```

Output:

```text
Before function
Hello
After function
```

### 19. Decorator execution

This:

```python
@my_decorator
def greet():
    print("Hello")
```

Is equivalent to:

```python
def greet():
    print("Hello")

greet = my_decorator(greet)
```

The decorator receives the original function and returns a replacement callable.

### 20. Decorators with arguments

A reusable decorator should generally support arbitrary positional and keyword arguments.

```python
from functools import wraps

def timer(func):

    @wraps(func)
    def wrapper(*args, **kwargs):

        import time

        start = time.perf_counter()

        result = func(*args, **kwargs)

        end = time.perf_counter()

        print(f"Execution time: {end - start:.4f}")

        return result

    return wrapper
```

Usage:

```python
@timer
def calculate(a, b):
    return a + b
```

Important:
- `*args` forwards positional arguments.
- `**kwargs` forwards keyword arguments.
- `return result` preserves the original return value.
- `@wraps(func)` preserves useful function metadata.

### 21. Decorator with its own arguments

A decorator can accept configuration:

```python
from functools import wraps

def repeat(times):

    def decorator(func):

        @wraps(func)
        def wrapper(*args, **kwargs):

            result = None

            for _ in range(times):
                result = func(*args, **kwargs)

            return result

        return wrapper

    return decorator


@repeat(3)
def greet():
    print("Hello")
```

There are three function levels:
1. `repeat()` accepts decorator configuration.
2. `decorator()` receives the original function.
3. `wrapper()` executes the original function.

### 22. Retry decorator

A retry decorator is useful when testing systems with transient failures.

```python
from functools import wraps
import time

def retry(max_attempts=3, delay=1):

    def decorator(func):

        @wraps(func)
        def wrapper(*args, **kwargs):

            for attempt in range(max_attempts):

                try:
                    return func(*args, **kwargs)

                except TimeoutError:

                    if attempt == max_attempts - 1:
                        raise

                    time.sleep(delay)

        return wrapper

    return decorator
```

Usage:

```python
@retry(max_attempts=3, delay=1)
def call_api():
    print("Calling API")
```

Important:
- Retry only failures that may be transient.
- Do not retry every exception.
- Consider idempotency before retrying POST or other operations that might create duplicate effects.
- Add logging and backoff in production implementations.

## PART 6: GENERATORS AND ITERATORS

### 23. What is an iterator?

An iterator is an object that produces values one at a time.

It implements:
- `__iter__()`
- `__next__()`

Example:

```python
numbers = [10, 20, 30]

iterator = iter(numbers)

print(next(iterator))
print(next(iterator))
print(next(iterator))
```

Output:

```text
10
20
30
```

### 24. What is a generator?

A generator is a convenient way to create an iterator using `yield`.

```python
def generate_numbers():

    yield 10
    yield 20
    yield 30


for number in generate_numbers():
    print(number)
```

Output:

```text
10
20
30
```

### 25. return vs yield

| return | yield |
|---|---|
| Returns a value and finishes the function | Produces a value and suspends the generator |
| Does not resume that function call | Can resume from the suspended point |
| Common for normal functions | Common for generators |

### 26. Why use generators?

Generators:
- Produce values lazily.
- Avoid building large collections in memory.
- Are useful for processing large files.
- Support streaming data.

Example:

```python
def read_numbers(limit):

    for number in range(limit):
        yield number


for number in read_numbers(5):
    print(number)
```

## PART 7: OOP

### 27. What is object-oriented programming?

OOP organizes code around classes and objects.

A class defines a structure and behavior.

An object is an instance of a class.

```python
class User:

    def __init__(self, name):
        self.name = name

    def greet(self):
        return f"Hello {self.name}"


user = User("Rahul")

print(user.greet())
```

### 28. The four OOP principles

**Encapsulation**

Combining data and related behavior inside a class and controlling how internal state is accessed.

**Inheritance**

A child class reuses or extends behavior from a parent class.

**Polymorphism**

Different objects can provide different implementations of the same interface.

**Abstraction**

Exposing essential behavior while hiding unnecessary implementation details.

### 29. Inheritance

```python
class BaseAPIClient:

    def get(self, endpoint):
        print(f"GET {endpoint}")


class UserAPIClient(BaseAPIClient):

    def get_user(self, user_id):
        return self.get(f"/users/{user_id}")
```

`UserAPIClient` inherits the `get()` method.

### 30. super()

`super()` allows a child class to call behavior from its parent class.

```python
class BaseClient:

    def __init__(self, base_url):
        self.base_url = base_url


class UserClient(BaseClient):

    def __init__(self, base_url, token):
        super().__init__(base_url)
        self.token = token
```

### 31. Class variables vs instance variables

```python
class User:

    application = "PyTestForge"

    def __init__(self, name):
        self.name = name
```

- `application` is a class variable shared through the class.
- `name` is an instance variable belonging to each object.

### 32. Instance, class and static methods

```python
class Calculator:

    application = "Calculator"

    def add(self, a, b):
        return a + b

    @classmethod
    def get_application(cls):
        return cls.application

    @staticmethod
    def multiply(a, b):
        return a * b
```

| Method | First argument | Typical purpose |
|---|---|---|
| Instance method | `self` | Uses instance state |
| Class method | `cls` | Uses class-level state |
| Static method | None automatically | Utility behavior |

### 33. Composition

Composition means one object contains or uses another object.

Example:

```python
class Logger:

    def log(self, message):
        print(message)


class APIClient:

    def __init__(self):
        self.logger = Logger()

    def get(self, endpoint):
        self.logger.log(f"GET {endpoint}")
```

Composition is often preferable to inheritance when a class simply needs to use another object's functionality.

## PART 8: EXCEPTION HANDLING

### 34. What is an exception?

An exception is an event that interrupts normal program execution.

Example:

```python
number = int("abc")
```

This raises `ValueError`.

### 35. try, except, else and finally

```python
try:

    result = 10 / 2

except ZeroDivisionError:

    print("Cannot divide by zero")

else:

    print(result)

finally:

    print("Execution completed")
```

Execution:
- `try`: Executes the main operation.
- `except`: Handles matching exceptions.
- `else`: Executes if no exception occurred.
- `finally`: Executes during cleanup.

### 36. Raising exceptions

```python
def validate_age(age):

    if age < 0:
        raise ValueError("Age cannot be negative")

    return True
```

Use `raise` to signal an invalid condition.

### 37. Custom exceptions

```python
class APIError(Exception):
    pass


def validate_response(status_code):

    if status_code >= 500:
        raise APIError("Server error detected")
```

Custom exceptions make application-specific failures easier to identify.

### 38. Bare raise vs raise exception

Inside an exception handler:

```python
try:
    operation()

except TimeoutError:
    log_error()
    raise
```

A bare `raise` re-raises the currently handled exception while preserving its traceback.

Using `raise exc` can change traceback presentation.

## PART 9: CONTEXT MANAGERS

### 39. What is a context manager?

A context manager manages setup and cleanup automatically.

Example:

```python
with open("data.txt", "r") as file:
    content = file.read()
```

The file is closed automatically when the `with` block exits.

### 40. Why use context managers?

They help manage:
- Files.
- HTTP clients.
- Database connections.
- Locks.
- Other external resources.

Example using HTTPX:

```python
import httpx

with httpx.Client(
    base_url="https://api.example.com"
) as client:

    response = client.get("/users")
```

The client is closed automatically after leaving the block.

### 41. Custom context manager

A class can implement:

- `__enter__()`
- `__exit__()`

Example:

```python
class Resource:

    def __enter__(self):
        print("Resource opened")
        return self

    def __exit__(
        self,
        exc_type,
        exc_value,
        traceback
    ):
        print("Resource closed")


with Resource():
    print("Using resource")
```

Output:

```text
Resource opened
Using resource
Resource closed
```

### 42. contextlib.contextmanager

You can also create context managers using a generator.

```python
from contextlib import contextmanager

@contextmanager
def resource():

    print("Setup")

    try:
        yield
    finally:
        print("Cleanup")


with resource():
    print("Working")
```

## PART 10: FILE HANDLING AND JSON

### 43. Reading files

```python
with open("data.txt", "r") as file:
    content = file.read()
```

### 44. Writing files

```python
with open("data.txt", "w") as file:
    file.write("Hello Python")
```

### 45. JSON handling

```python
import json

user = {
    "id": 101,
    "name": "Rahul"
}

json_data = json.dumps(user)

print(json_data)
```

`json.dumps()` converts a Python object into a JSON string.

```python
data = json.loads(json_data)
```

`json.loads()` converts a JSON string into a Python object.

For files:

```python
with open("user.json", "w") as file:
    json.dump(user, file, indent=4)
```

### 46. Difference between dumps and dump

| Function | Purpose |
|---|---|
| `json.dumps()` | Python object to JSON string |
| `json.dump()` | Python object to JSON file |
| `json.loads()` | JSON string to Python object |
| `json.load()` | JSON file to Python object |

## PART 11: ASYNC PYTHON

### 47. What is asynchronous programming?

Asynchronous programming allows a program to perform other work while an I/O operation is waiting.

It is especially useful for:
- HTTP requests.
- Database operations with async drivers.
- Network operations.
- Concurrent I/O workloads.

### 48. async and await

```python
import asyncio

async def get_user():

    print("Fetching user")

    await asyncio.sleep(1)

    print("User received")


asyncio.run(get_user())
```

- `async def` defines a coroutine function.
- `await` waits for an awaitable operation.
- `asyncio.run()` runs a coroutine from synchronous code.

### 49. Concurrency using gather

```python
import asyncio

async def check_user():
    await asyncio.sleep(2)
    print("User checked")


async def check_order():
    await asyncio.sleep(1)
    print("Order checked")


async def main():

    await asyncio.gather(
        check_user(),
        check_order()
    )


asyncio.run(main())
```

Both operations can make progress concurrently.

### 50. create_task()

```python
import asyncio

async def operation():
    await asyncio.sleep(1)
    return "Completed"


async def main():

    task = asyncio.create_task(operation())

    result = await task

    print(result)


asyncio.run(main())
```

`create_task()` schedules a coroutine to run as a task.

### 51. Concurrency vs parallelism

| Concurrency | Parallelism |
|---|---|
| Multiple tasks make progress during overlapping periods | Multiple tasks execute at the same instant |
| Useful for I/O workloads | Useful for suitable CPU workloads |
| Can use one event loop thread | Often uses multiple CPU cores or processes |

### 52. HTTPX AsyncClient

```python
import asyncio
import httpx


async def main():

    async with httpx.AsyncClient() as client:

        response = await client.get(
            "https://jsonplaceholder.typicode.com/users/1"
        )

        print(response.status_code)


asyncio.run(main())
```

Use `AsyncClient` when you need asynchronous HTTP operations.

## PART 12: MULTITHREADING AND MULTIPROCESSING

### 53. Threading

Threading allows multiple threads to run within one process.

Useful for many I/O-bound operations.

```python
from concurrent.futures import ThreadPoolExecutor

def task(number):
    return number * 2


with ThreadPoolExecutor(max_workers=3) as executor:

    results = list(
        executor.map(task, [1, 2, 3])
    )

print(results)
```

Output:

```text
[2, 4, 6]
```

### 54. Multiprocessing

Multiprocessing uses separate processes.

It can help with CPU-intensive tasks.

```python
from concurrent.futures import ProcessPoolExecutor

def square(number):
    return number * number


if __name__ == "__main__":

    with ProcessPoolExecutor() as executor:

        results = list(
            executor.map(square, [1, 2, 3])
        )

    print(results)
```

Output:

```text
[1, 4, 9]
```

### 55. Threading vs multiprocessing vs asyncio

| Technique | Common use |
|---|---|
| Threading | I/O-bound work |
| Multiprocessing | CPU-bound work |
| asyncio | Concurrent asynchronous I/O |

Python's Global Interpreter Lock affects CPU-bound execution of Python bytecode in ordinary CPython builds. Multiprocessing can use multiple processes to achieve CPU parallelism.

## PART 13: PYTHON TESTING AND CODE QUALITY

### 56. Type hints

Type hints make code easier to understand and maintain.

```python
def add(a: int, b: int) -> int:
    return a + b
```

Python does not enforce these annotations automatically at runtime.

Static type checkers can inspect them.

### 57. Dataclasses

Dataclasses reduce boilerplate for classes that mainly store data.

```python
from dataclasses import dataclass


@dataclass
class User:
    id: int
    name: str
    email: str
```

Create an object:

```python
user = User(
    id=101,
    name="Rahul",
    email="rahul@example.com"
)
```

### 58. Logging

Use logging instead of relying on print statements in application code.

```python
import logging

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)

logger.info("API request started")
logger.error("API request failed")
```

Common levels:

- DEBUG
- INFO
- WARNING
- ERROR
- CRITICAL

Avoid logging passwords, access tokens or other secrets.

### 59. Virtual environments and dependencies

A virtual environment isolates project dependencies.

With uv:

```powershell
uv sync
```

Add a runtime dependency:

```powershell
uv add httpx
```

Add a development dependency:

```powershell
uv add --dev pytest
```

Run a command in the project environment:

```powershell
uv run pytest -v
```

## PART 14: PYTHON INTERVIEW QUESTIONS

**Q1. What is the difference between mutable and immutable objects?**

Mutable objects can be changed after creation. Immutable objects cannot be changed in place.

**Q2. What is the difference between list and tuple?**

Lists are mutable; tuples are immutable.

**Q3. What is the difference between *args and **kwargs?**

`*args` collects positional arguments. `**kwargs` collects keyword arguments.

**Q4. What is a closure?**

An inner function that retains access to variables from its enclosing scope.

**Q5. What is a decorator?**

A callable that wraps another callable to extend its behavior.

**Q6. Why use functools.wraps?**

It preserves metadata such as the original function's name and docstring.

**Q7. What is a generator?**

An iterator-producing function that uses `yield` to produce values lazily.

**Q8. What is the difference between return and yield?**

`return` finishes a function call. `yield` produces a value and suspends the generator so it can resume later.

**Q9. What are the four principles of OOP?**

Encapsulation, inheritance, polymorphism and abstraction.

**Q10. What is super()?**

It provides access to methods from a parent or next class in the method resolution order.

**Q11. What is the difference between instance and class variables?**

Instance variables belong to individual objects. Class variables are associated with the class.

**Q12. What is exception handling?**

A mechanism for handling runtime errors so the program can respond or clean up appropriately.

**Q13. What is the difference between raise and raise exc?**

A bare `raise` re-raises the active exception. `raise exc` raises the specified exception object and can affect traceback presentation.

**Q14. What is a context manager?**

A mechanism for managing setup and cleanup around a block of code.

**Q15. What is the difference between dumps and loads?**

`dumps` serializes Python data to a JSON string. `loads` parses a JSON string into Python data.

**Q16. What is asyncio?**

Python's asynchronous programming library for concurrent I/O workloads.

**Q17. What is the difference between concurrency and parallelism?**

Concurrency means multiple tasks can make progress over overlapping periods. Parallelism means tasks execute simultaneously.

**Q18. What is the difference between threading and multiprocessing?**

Threading uses multiple threads within one process. Multiprocessing uses separate processes.

**Q19. What is a dataclass?**

A decorator and related functionality that simplify classes primarily used to store data.

**Q20. Why use logging instead of print?**

Logging provides levels, structured configuration, and flexible output destinations.

## PART 15: PRACTICAL SDET APPLICATIONS

| Python concept | SDET application |
|---|---|
| Decorators | Retry, logging, timing |
| Closures | Configurable functions |
| Generators | Large test-data generation |
| OOP | Reusable API clients |
| Inheritance | Shared API client functionality |
| Composition | Combining clients and helpers |
| Exception handling | HTTP and database error handling |
| Context managers | HTTP clients and database resources |
| JSON | API payload validation |
| Asyncio | Concurrent API requests |
| Dataclasses | Structured test data |
| Logging | Debugging test failures |
| Type hints | Maintainable automation frameworks |

## FINAL REVISION CHECKLIST

- [ ] Mutable and immutable objects.
- [ ] Lists, tuples, sets and dictionaries.
- [ ] Functions and default arguments.
- [ ] *args and **kwargs.
- [ ] Lambda, map, filter and comprehensions.
- [ ] Closures and late binding.
- [ ] Decorators and decorator arguments.
- [ ] Retry decorator.
- [ ] Iterators and generators.
- [ ] OOP and its four principles.
- [ ] Inheritance, composition and super().
- [ ] Exception handling and custom exceptions.
- [ ] Context managers.
- [ ] JSON and file handling.
- [ ] Asyncio and HTTPX AsyncClient.
- [ ] Threading and multiprocessing.
- [ ] Type hints, dataclasses and logging.

**Mastery rule:** You should be able to implement a concept independently, explain why it is useful, and apply it to a real testing scenario.