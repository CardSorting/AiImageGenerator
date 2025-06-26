# Mockup Architecture - Clean Architecture Implementation

## Overview

This directory implements Clean Architecture principles for the mockup generation system, following SOLID principles and ensuring high maintainability, testability, and extensibility.

## Architecture Layers

### 1. Domain Layer (`domain/`)
- **Entities**: Core business objects (Product, Mockup, User)
- **Value Objects**: Immutable objects representing concepts (AspectRatio, ProductCategory)
- **Domain Services**: Business logic that doesn't belong to entities
- **Repositories**: Abstract interfaces for data access

### 2. Application Layer (`application/`)
- **Use Cases**: Application-specific business rules
- **DTOs**: Data Transfer Objects for layer communication
- **Interfaces**: Abstract definitions for external dependencies
- **Services**: Application services coordinating use cases

### 3. Infrastructure Layer (`infrastructure/`)
- **Repositories**: Concrete implementations of domain repositories
- **External Services**: Third-party service integrations
- **Persistence**: Data storage implementations
- **Adapters**: External API adapters

### 4. Presentation Layer (`presentation/`)
- **Controllers**: Entry points for external requests
- **Mappers**: Domain <-> DTO conversion
- **Validators**: Input validation logic

## SOLID Principles Implementation

### Single Responsibility Principle (SRP)
- Each class has one reason to change
- Generators focus only on mockup creation
- Repositories handle only data access
- Services coordinate specific workflows

### Open/Closed Principle (OCP)
- System is open for extension (new generators, categories)
- Closed for modification (existing code unchanged)
- Factory pattern enables easy addition of new types

### Liskov Substitution Principle (LSP)
- All generator implementations are interchangeable
- Repository implementations can be swapped
- Interface contracts are respected

### Interface Segregation Principle (ISP)
- Specific interfaces for different responsibilities
- Clients depend only on methods they use
- No forced implementation of unused methods

### Dependency Inversion Principle (DIP)
- High-level modules don't depend on low-level modules
- Both depend on abstractions
- Dependencies injected through constructors

## Directory Structure

```
services/mockup_architecture/
├── domain/
│   ├── entities/
│   ├── value_objects/
│   ├── services/
│   └── repositories/
├── application/
│   ├── use_cases/
│   ├── dtos/
│   ├── interfaces/
│   └── services/
├── infrastructure/
│   ├── repositories/
│   ├── external_services/
│   ├── persistence/
│   └── adapters/
├── presentation/
│   ├── controllers/
│   ├── mappers/
│   └── validators/
└── shared/
    ├── exceptions/
    ├── utils/
    └── types/
```

## Design Patterns Used

1. **Repository Pattern**: Data access abstraction
2. **Factory Pattern**: Object creation
3. **Strategy Pattern**: Algorithm selection
4. **Command Pattern**: Request encapsulation
5. **Observer Pattern**: Event handling
6. **Adapter Pattern**: External service integration
7. **Builder Pattern**: Complex object construction

## Benefits

- **Maintainability**: Clear separation of concerns
- **Testability**: Dependencies can be mocked
- **Extensibility**: Easy to add new features
- **Flexibility**: Implementation details can change
- **Reusability**: Components can be reused
- **Scalability**: Architecture supports growth