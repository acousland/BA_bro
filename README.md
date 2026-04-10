# Requirements Elicitation Backend with LangGraph

A sophisticated backend application that uses LangGraph to guide conversations through structured requirements elicitation processes. This tool helps business analysts, product managers, and development teams systematically gather, organize, and document project requirements through intelligent conversational workflows.

## Features

🤖 **Intelligent Conversation Flow**: Uses LangGraph to create a structured workflow through different phases of requirements gathering

📋 **Comprehensive Requirements Capture**: 
- Functional requirements
- Non-functional requirements  
- Stakeholder identification
- Constraints and assumptions
- Project context and goals

🔄 **Adaptive Routing**: Smart conversation routing based on context and completeness of gathered information

� **Configuration-Driven**: Complete workflow logic defined in JSON configuration files - no code changes needed for flow modifications

�📊 **Multiple Export Formats**: Generate requirements documents in Markdown, JSON, CSV, and User Story formats

🚀 **REST API**: Complete FastAPI backend with endpoints for conversation management

🎨 **LangGraph Studio Integration**: Visual workflow designer and debugger

## Architecture

The application consists of several key components:

- **Configuration System** (`workflow_config.json`, `configurable_workflow.py`) - JSON-driven workflow definition and dynamic graph building
- **LangGraph Workflow** (`studio_workflow.py`) - Orchestrates the conversation flow through different requirements elicitation phases
- **State Management** (`models.py`) - Pydantic models for conversation state, requirements, and stakeholder data
- **FastAPI Backend** (`main.py`) - REST API endpoints for conversation management
- **Document Generator** (`document_generator.py`) - Exports structured requirements documents
- **Configuration Manager** (`config_manager.py`) - CLI tools for managing workflow configuration
- **Testing Suite** (`test_api.py`) - Comprehensive tests and example conversations

## Installation

1. **Clone the repository and navigate to the project directory**

2. **Set up Python environment** (Python 3.8+ required):
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**:
Copy the `.env` file and add your OpenAI API key:
```bash
cp .env .env.local
# Edit .env.local and add your OPENAI_API_KEY
```

## Usage

### Starting the Server

```bash
python main.py
```

The server will start on `http://127.0.0.1:8000`

### API Documentation

Once the server is running, visit:
- **Interactive API docs**: `http://127.0.0.1:8000/docs`
- **ReDoc documentation**: `http://127.0.0.1:8000/redoc`

### **Configuration Management:**

The entire workflow is now configuration-driven! Modify conversation flows without changing code:

```bash
# Validate your configuration
python config_manager.py validate

# List all conversation phases
python config_manager.py list

# Get details about a specific phase
python config_manager.py info project_discovery

# Create configuration backup
python config_manager.py backup
```

**Edit `workflow_config.json` to:**
- Change conversation prompts
- Modify routing logic and conditions
- Add new conversation phases
- Update extraction rules
- Customize state management

See `CONFIGURATION_GUIDE.md` for complete details.

### **Basic API Workflow**

1. **Start a new conversation**:
```bash
curl -X POST "http://127.0.0.1:8000/conversations/start"
```

2. **Send messages**:
```bash
curl -X POST "http://127.0.0.1:8000/conversations/{session_id}/message" \
  -H "Content-Type: application/json" \
  -d '{"session_id": "your-session-id", "message": "I want to build an e-commerce website"}'
```

3. **Get conversation status**:
```bash
curl "http://127.0.0.1:8000/conversations/{session_id}/status"
```

4. **Export requirements**:
```bash
curl -X POST "http://127.0.0.1:8000/conversations/{session_id}/export?format=json"
```

## Conversation Phases

The application guides users through these structured phases:

1. **Introduction** - Welcome and setup
2. **Project Discovery** - Understanding project goals, scope, and context
3. **Stakeholder Identification** - Identifying all relevant stakeholders
4. **Functional Requirements** - What the system should do
5. **Non-Functional Requirements** - How well the system should perform  
6. **Constraints & Assumptions** - Limitations and assumptions
7. **Validation** - Review and confirm gathered requirements
8. **Documentation** - Generate structured requirements documents

## Testing

### Run the Test Suite

```bash
python test_api.py
```

Choose from:
1. **Full test suite** - Comprehensive API testing
2. **E-commerce example** - Pre-built conversation for an online jewelry store
3. **Mobile app example** - Task management app conversation

### Example Conversations

The test suite includes realistic example conversations:

- **E-commerce Website**: Jewelry store with inventory management
- **Mobile App**: Task management and productivity application

## API Endpoints

### Conversation Management
- `POST /conversations/start` - Start new conversation
- `POST /conversations/{session_id}/message` - Send message
- `GET /conversations/{session_id}/status` - Get conversation status
- `GET /conversations/{session_id}/history` - Get conversation history
- `GET /conversations` - List all conversations
- `DELETE /conversations/{session_id}` - Delete conversation

### Requirements & Data
- `GET /conversations/{session_id}/requirements` - Get requirements
- `GET /conversations/{session_id}/stakeholders` - Get stakeholders
- `POST /conversations/{session_id}/export` - Export requirements document

## Data Models

### ConversationState
Tracks the complete conversation state including:
- Current phase and progress
- Project context (name, type, goals, budget, timeline)
- Stakeholder information
- Requirements (functional, non-functional, constraints, assumptions)
- Conversation history

### Requirement
Represents individual requirements with:
- Type (functional, non_functional, constraint, assumption)
- Category, description, priority (MoSCoW)
- Associated stakeholder and status
- Additional notes

### Stakeholder
Captures stakeholder details:
- Name, role, department
- Influence and interest levels
- Contact information

## Customization

### Adding New Phases
1. Add new phase to `ConversationState.current_phase` enum
2. Create new node function in `RequirementsElicitationWorkflow`
3. Add routing logic and conditional edges
4. Update suggested questions in `main.py`

### Enhancing Extraction
The current implementation uses rule-based extraction. You can enhance it with:
- Named Entity Recognition (NER) models
- Custom LLM prompts for structured data extraction
- Integration with external requirements management tools

### Custom Export Formats
Add new export formats in `document_generator.py`:
- Word documents (using python-docx)
- PDF reports (using reportlab)
- Jira/Azure DevOps integration
- Confluence pages

## Production Considerations

### Security
- Add authentication and authorization
- Implement rate limiting
- Validate and sanitize inputs
- Use HTTPS in production

### Scalability
- Replace in-memory storage with database (PostgreSQL, MongoDB)
- Add Redis for session management
- Implement conversation persistence
- Add background task queues

### Monitoring
- Add logging and metrics
- Implement health checks  
- Add conversation analytics
- Monitor LLM usage and costs

## Dependencies

- **LangChain & LangGraph**: LLM orchestration and workflow management
- **FastAPI**: Modern web framework for the API
- **Pydantic**: Data validation and serialization
- **OpenAI**: LLM provider (configurable)
- **Uvicorn**: ASGI server

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is open source and available under the MIT License.

## Support

For questions, issues, or contributions:
- Open an issue on GitHub
- Check the API documentation at `/docs`
- Review the test examples for usage patterns

---

Built with ❤️ for better requirements engineering processes.