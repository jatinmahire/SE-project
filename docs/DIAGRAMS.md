# UML Diagrams — AI Requirements Engineering System

This document contains all UML diagrams for the project. All diagrams use **Mermaid syntax** and render automatically on GitHub, GitLab, and most Markdown viewers.

---

## 1. Use Case Diagram

> Shows the interactions between actors and the system.

```mermaid
graph TB
    User((👤 Developer/User))
    Admin((👨‍💼 Admin))
    AI((🤖 AI Service))
    DB((💾 Database))

    User -->|Submits requirement| UC1[Convert Text to Requirement]
    User -->|Views| UC2[Browse Dashboard]
    User -->|Filters| UC3[Filter Requirements]
    User -->|Clicks row| UC4[View Details]

    Admin -->|Manages| UC5[Manage Requirements]
    Admin -->|Reviews| UC6[Review Statistics]

    UC1 -->|Calls| AI
    UC1 -->|Saves to| DB
    UC2 -->|Reads from| DB
    UC3 -->|Queries| DB
    UC4 -->|Reads from| DB
    UC5 -->|Updates| DB
    UC6 -->|Aggregates| DB

    style User fill:#3b82f6,color:#fff
    style Admin fill:#16a34a,color:#fff
    style AI fill:#a855f7,color:#fff
    style DB fill:#ea580c,color:#fff
```

---

## 2. Class Diagram

> Shows system structure and relationships between components.

```mermaid
classDiagram
    class FlaskApp {
        +CORS cors
        +Blueprint analyze_bp
        +Blueprint requirements_bp
        +run()
        +error_handlers()
    }

    class AnalyzeRoute {
        +analyze() POST
        -validate_input()
    }

    class RequirementsRoute {
        +list_requirements() GET
        +get_requirement(id) GET
        +get_stats() GET
        -apply_filters()
    }

    class AIService {
        -API_KEY: str
        -MODEL: str
        -SYSTEM_PROMPT: str
        +process_requirement(input) dict
        -validate_response()
    }

    class RequirementModel {
        +save_requirement(data) dict
        +get_all_requirements() dict
        +get_requirement_by_id(id) dict
    }

    class Database {
        +get_db_connection()
        +close_connection()
        +init_database()
    }

    class Requirement {
        +int id
        +str title
        +str description
        +str type
        +str priority
        +str module
        +str actor
        +str status
        +str formalization
        +datetime created_at
    }

    FlaskApp --> AnalyzeRoute
    FlaskApp --> RequirementsRoute
    AnalyzeRoute --> AIService
    AnalyzeRoute --> RequirementModel
    RequirementsRoute --> RequirementModel
    RequirementModel --> Database
    RequirementModel ..> Requirement : creates
```

---

## 3. Sequence Diagram — AI Requirement Processing

> Shows the complete flow when a user submits a natural language requirement.

```mermaid
sequenceDiagram
    actor User
    participant Frontend as Frontend (chat.js)
    participant Backend as Backend (Flask)
    participant AIService as AI Service
    participant LLM as External LLM API
    participant DB as SQLite Database

    User->>Frontend: Types requirement
    User->>Frontend: Clicks Send
    Frontend->>Frontend: Validate input
    Frontend->>Backend: POST /api/analyze

    Backend->>Backend: Validate JSON body
    Backend->>AIService: process_requirement(text)
    AIService->>AIService: Build prompt
    AIService->>LLM: HTTPS POST with prompt
    LLM-->>AIService: JSON response
    AIService->>AIService: Parse & validate
    AIService-->>Backend: Structured data

    Backend->>DB: save_requirement(data)
    DB-->>Backend: id, success

    Backend-->>Frontend: 200 OK + data
    Frontend->>Frontend: Render in chat
    Frontend->>User: Show result
    Frontend->>User: Show toast notification
```

---

## 4. Sequence Diagram — Dashboard Loading

> Shows how the dashboard loads and updates.

```mermaid
sequenceDiagram
    actor User
    participant Browser
    participant Backend
    participant DB

    User->>Browser: Opens dashboard.html
    Browser->>Backend: GET /api/stats
    Backend->>DB: SELECT all requirements
    DB-->>Backend: Rows
    Backend->>Backend: Calculate stats
    Backend-->>Browser: Stats JSON
    Browser->>Browser: Update stat cards
    Browser->>Browser: Render Chart.js charts

    Browser->>Backend: GET /api/requirements
    Backend->>DB: SELECT * FROM requirements
    DB-->>Backend: Rows
    Backend-->>Browser: Requirements JSON
    Browser->>Browser: Render table

    User->>Browser: Selects filter
    Browser->>Backend: GET /api/requirements?priority=P0
    Backend->>DB: SELECT filtered
    DB-->>Backend: Filtered rows
    Backend-->>Browser: Filtered JSON
    Browser->>Browser: Update table

    Note over Browser,Backend: Auto-refresh every 30s
```

---

## 5. Component Diagram

> Shows high-level system components and dependencies.

```mermaid
graph TB
    subgraph "Client Browser"
        HTML[HTML Pages]
        CSS[CSS Stylesheets]
        JS[JavaScript Modules]
        Chart[Chart.js Library]
    end

    subgraph "Backend Server"
        Flask[Flask App]
        Routes[Route Handlers]
        Services[Service Layer]
        Models[Data Models]
    end

    subgraph "External Services"
        LLM[LLM API]
    end

    subgraph "Storage"
        SQLite[(SQLite DB)]
        ENV[.env Config]
    end

    HTML --> JS
    JS --> CSS
    JS --> Chart
    JS -.HTTP/JSON.-> Flask

    Flask --> Routes
    Routes --> Services
    Routes --> Models
    Services -.HTTPS.-> LLM
    Models --> SQLite
    Flask --> ENV

    style HTML fill:#dbeafe
    style JS fill:#fef3c7
    style Flask fill:#dcfce7
    style LLM fill:#fce7f3
    style SQLite fill:#fed7aa
```

---

## 6. State Diagram — Requirement Lifecycle

> Shows the states a requirement goes through.

```mermaid
stateDiagram-v2
    [*] --> Draft: User types
    Draft --> Processing: Submit to AI
    Processing --> Generated: AI succeeds
    Processing --> Failed: AI fails
    Failed --> Draft: User retries

    Generated --> Pending: Auto-saved
    Pending --> InReview: Admin reviews
    InReview --> Approved: Accept
    InReview --> Pending: Needs changes
    Approved --> [*]

    note right of Generated
        Has JML formalization
        Has acceptance criteria
        Has dependencies
    end note
```

---

## 7. Activity Diagram — User Workflow

> Shows the typical user journey.

```mermaid
graph TD
    Start([Start]) --> Open[Open chat.html]
    Open --> Type[Type requirement<br/>in natural language]
    Type --> Send[Click Send]
    Send --> Validate{Valid input?}

    Validate -->|No| Error[Show error toast]
    Error --> Type

    Validate -->|Yes| Loading[Show loading spinner]
    Loading --> AI[AI processes input]
    AI --> Success{Success?}

    Success -->|No| ErrorMsg[Show error message]
    ErrorMsg --> Type

    Success -->|Yes| Display[Display structured<br/>requirement with JML]
    Display --> Save[Save to database]
    Save --> Toast[Show success toast]
    Toast --> Choice{User action?}

    Choice -->|New requirement| Type
    Choice -->|View dashboard| Dashboard[Open dashboard.html]
    Dashboard --> Browse[Browse all requirements]
    Browse --> Filter[Apply filters]
    Filter --> Click[Click row for details]
    Click --> Details[View full JML spec]
    Details --> End([End])

    Choice -->|Done| End
```

---

## 8. ER Diagram — Database Schema

> Shows database entities and relationships.

```mermaid
erDiagram
    REQUIREMENTS ||--o{ CHAT_HISTORY : "logged in"
    USERS ||--o{ REQUIREMENTS : "creates (future)"

    REQUIREMENTS {
        int id PK
        string title
        text description
        string type
        string priority
        string module
        string actor
        string status
        text formalization
        timestamp created_at
        timestamp updated_at
    }

    CHAT_HISTORY {
        int id PK
        text user_message
        text ai_response
        int requirement_id FK
        timestamp created_at
    }

    USERS {
        int id PK
        string username UK
        string role
        timestamp created_at
    }
```

---

## 9. Deployment Diagram

> Shows how the system is deployed.

```mermaid
graph TB
    subgraph "User Device"
        Browser[Web Browser]
    end

    subgraph "Local Server (Development)"
        FlaskServer[Flask Dev Server :5000]
        DBFile[(app.db file)]
        Backend[Backend Code]
    end

    subgraph "Internet"
        AICloud[LLM API<br/>HTTPS]
    end

    Browser -->|HTTP localhost| FlaskServer
    FlaskServer --> Backend
    Backend --> DBFile
    Backend -->|HTTPS| AICloud

    style Browser fill:#dbeafe
    style FlaskServer fill:#dcfce7
    style AICloud fill:#fce7f3
```

---

## 10. Package Diagram

> Shows code organization.

```mermaid
graph TB
    subgraph "ai-requirements-system"
        subgraph "backend"
            App[app.py]
            subgraph "routes"
                R1[analyze_route.py]
                R2[requirements_route.py]
            end
            subgraph "services"
                S1[ai_service.py]
            end
            subgraph "models"
                M1[db.py]
                M2[requirement_model.py]
            end
        end

        subgraph "frontend"
            subgraph "pages"
                P1[chat.html]
                P2[dashboard.html]
            end
            subgraph "js"
                J1[chat.js]
                J2[dashboard.js]
            end
            subgraph "css"
                C1[style.css]
                C2[chat.css]
                C3[dashboard.css]
            end
        end

        subgraph "tests"
            T1[test_routes.py]
            T2[test_models.py]
            T3[test_ai_service.py]
        end

        subgraph "database"
            D1[schema.sql]
            D2[(app.db)]
        end
    end

    App --> R1
    App --> R2
    R1 --> S1
    R1 --> M2
    R2 --> M2
    M2 --> M1
    M1 --> D2
```

---

*Generated for AI Requirements Engineering System — Phase 19B*
