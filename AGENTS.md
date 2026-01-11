# AGENTS.md - Development Guidelines for Python & C++ Agents

## Quick Reference

**Python Build & Test:**
```bash
pip install -e .                    # Install in development mode
python -m unittest discover -v      # Run all Python tests
```

**C++ Build & Test:**
```bash
cmake -S . -B build                # Configure CMake
cmake --build build                # Build project
ctest --output-on-failure          # Run C++ tests
```

## Build Commands

### Python
- `pip install -e .` - Install package in development mode
- `python -m build` - Build distribution packages (requires build package)
- `pip install .` - Install from source
- `python setup.py build_ext --inplace` - Build C extensions in-place

### C++
- `cmake -S . -B build` - Configure build in 'build' directory
- `cmake --build build --config Release` - Build in Release mode
- `cmake --build build --config Debug` - Build in Debug mode
- `cmake --build build --target clean` - Clean build artifacts

## Test Commands

### Python (unittest)
- `python -m unittest discover` - Run all tests in test discovery mode
- `python -m unittest tests.test_module` - Run specific test module
- `python -m unittest tests.test_module.TestClass.test_method` - Run single test
- `python -m unittest -v` - Verbose output showing test names
- `coverage run -m unittest discover && coverage report` - Run with coverage

### C++ (Google Test)
- `ctest` - Run all tests configured in CMake
- `ctest --output-on-failure` - Show output only on test failures
- `ctest -R "TestName"` - Run tests matching regex pattern
- `./build/test_executable --gtest_filter=TestSuite.TestName` - Run specific test
- `ctest -V` - Verbose output

## Lint & Format Commands

### Python
- `black .` - Format code with Black (PEP 8 compliant)
- `flake8 .` - Lint code for PEP 8 violations and common issues
- `isort .` - Sort and organize imports
- `mypy .` - Static type checking

### C++
- `clang-format -i $(find . -name "*.cpp" -o -name "*.hpp")` - Format C++ files
- `clang-tidy $(find . -name "*.cpp") -p build` - Static analysis with compile commands
- `cppcheck --enable=all --std=c++17 --platform=unix64 .` - Additional static analysis

## Code Style Guidelines

### Python
- **Formatting**: Use Black for consistent formatting (88 char line length)
- **Naming**: snake_case for functions/variables, PascalCase for classes
- **Imports**: Group by type (stdlib → third-party → local), use absolute imports
- **Types**: Use type hints, validate with mypy
- **Docstrings**: Use Google style docstrings for all public functions/classes
- **Error Handling**: Use specific exceptions, avoid bare except clauses

### C++
- **Formatting**: Use clang-format with Google style configuration
- **Naming**: snake_case for functions/variables, PascalCase for classes/types
- **Headers**: Use #pragma once, include guards as fallback
- **RAII**: Use smart pointers (unique_ptr, shared_ptr) instead of raw pointers
- **Exceptions**: Use exceptions for error handling, document noexcept where applicable
- **Documentation**: Use Doxygen comment blocks (///) for public APIs

## Project Structure

### Python Project Layout
```
project/
├── src/
│   └── package_name/
│       ├── __init__.py
│       ├── module.py
│       └── submodule/
├── tests/
│   ├── __init__.py
│   ├── test_module.py
│   └── test_submodule.py
├── pyproject.toml
├── README.md
└── examples/
```

### C++ Project Layout (CMake)
```
project/
├── CMakeLists.txt
├── include/
│   └── project_name/
│       └── header.hpp
├── src/
│   └── implementation.cpp
├── tests/
│   ├── CMakeLists.txt
│   └── test_main.cpp
├── cmake/
│   └── modules/
├── build/          # Generated
├── README.md
└── docs/
```

## Git Workflow

### Commit Messages
- Format: `type(scope): description`
- Types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`
- Example: `feat(parser): add support for nested expressions`

### Branch Naming
- Features: `feature/description-of-feature`
- Bug fixes: `bugfix/issue-description`
- Hotfixes: `hotfix/critical-fix`

## Security Best Practices

### Python
- Validate all user inputs with appropriate type checking
- Use parameterized queries for database operations
- Never store secrets in source code (use environment variables)
- Regularly update dependencies for security patches

### C++
- Use RAII to prevent resource leaks
- Validate array bounds and string lengths
- Use secure functions (strncpy vs strcpy)
- Regularly update compiler and dependencies
- Enable AddressSanitizer in debug builds

## Documentation Standards

### Python
- All public functions/classes must have Google-style docstrings
- Include type information in docstrings when not using type hints
- Document parameters, return values, and raised exceptions
- Use Sphinx for API documentation generation

### C++
- Use Doxygen comment blocks for all public APIs
- Document function parameters, return values, and exceptions
- Use @brief and @details for comprehensive descriptions
- Generate documentation with Doxygen</content>
<parameter name="filePath">AGENTS.md