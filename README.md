# LogSense AI Chatbot

🤖 An intelligent log analysis chatbot powered by Groq's Llama 3.3 70B model, designed to analyze system logs and provide actionable insights.

## 📋 Overview

LogSense AI Chatbot is a sophisticated log analysis tool that leverages cutting-edge AI technology to automatically analyze system logs, identify root causes, and suggest fixes for various IT issues. The system provides both a REST API and an interactive Streamlit web interface for seamless integration and user interaction.

## 🏗️ Architecture

### System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        LogSense ChatBot                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────────┐    ┌──────────────────┐    ┌─────────────┐ │
│  │   Streamlit     │    │   FastAPI        │    │   Groq AI   │ │
│  │   Web UI        │◄──►│   REST API       │◄──►│   Service   │ │
│  │   (Port 8501)   │    │   (Port 8000)    │    │   (Llama 3.3)│ │
│  └─────────────────┘    └──────────────────┘    └─────────────┘ │
│           │                       │                      │     │
│           │                       │                      │     │
│  ┌─────────────────┐    ┌──────────────────┐    ┌─────────────┐ │
│  │   Session       │    │   Chatbot        │    │   Log       │ │
│  │   State         │    │   Service        │    │   Analyzer  │ │
│  │   Management    │    │   Layer          │    │   Engine    │ │
│  └─────────────────┘    └──────────────────┘    └─────────────┘ │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │                 Configuration Layer                         │ │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │ │
│  │  │   .env      │  │   Settings  │  │   Error Handling    │  │ │
│  │  │   File      │  │   Manager   │  │   & Fallbacks       │  │ │
│  │  └─────────────┘  └─────────────┘  └─────────────────────┘  │ │
│  └─────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

### Component Architecture

#### 1. **Frontend Layer**
- **Streamlit Web Interface** (`streamlit_app.py`)
  - Interactive chat UI with real-time messaging
  - Sample log templates for quick testing
  - Analysis history and statistics dashboard
  - Responsive design with custom CSS styling

#### 2. **API Layer**
- **FastAPI REST Service** (`src/main.py`, `src/api/routes.py`)
  - RESTful API endpoints for log analysis
  - Automatic API documentation with Swagger UI
  - Asynchronous request handling
  - Input validation and error handling

#### 3. **Service Layer**
- **Chatbot Service** (`src/chatbot/chatbot_service.py`)
  - Business logic orchestration
  - Log preprocessing and validation
  - Service coordination between components

#### 4. **AI Engine Layer**
- **Log Analyzer** (`src/ai_engine/analyzer.py`)
  - Groq AI integration using Llama 3.3 70B model
  - Intelligent prompt engineering for log analysis
  - Error handling with fallback to mock responses
  - Structured output generation (Root Cause, Reasons, Fixes)

#### 5. **Configuration Layer**
- **Settings Manager** (`src/config/settings.py`)
  - Environment variable management
  - API key configuration
  - Application settings and constants

### Data Flow

```
User Input (Logs) → Streamlit UI → FastAPI API → Chatbot Service → Log Analyzer → Groq AI → Analysis Result → UI Display
```

1. **Input Processing**: Logs are received via Streamlit UI or API
2. **Preprocessing**: Logs are cleaned and formatted
3. **AI Analysis**: Groq AI processes logs and generates insights
4. **Response Formatting**: Results are structured and returned
5. **UI Display**: Analysis is presented in user-friendly format

## 🚀 Features

### Core Features
- ✅ **Intelligent Log Analysis**: AI-powered root cause identification
- ✅ **Multiple Interfaces**: Both REST API and web UI
- ✅ **Real-time Processing**: Fast analysis with streaming responses
- ✅ **Error Handling**: Robust fallback mechanisms
- ✅ **Session Management**: Persistent chat history and analysis tracking

### Advanced Features
- 🎯 **Custom Model Training**: Train models on your own log data
- 🤖 **Multiple AI Models**: Switch between Groq AI and custom models
- 🔄 **Model Comparison**: Compare performance between different models
- 📊 **Training Interface**: Web-based model training and evaluation
- 🎓 **Sample Datasets**: Pre-configured log scenarios for testing
- 📈 **Performance Metrics**: Accuracy tracking and model evaluation
- 🛡️ **Security**: API key management and secure communication
- 📱 **Responsive Design**: Mobile-friendly web interface

## 🛠️ Technology Stack

### Backend Technologies
- **Python 3.11+**: Core programming language
- **FastAPI**: High-performance web framework for APIs
- **Groq**: AI service provider with Llama 3.3 70B model
- **Uvicorn**: ASGI server for FastAPI
- **Pydantic**: Data validation and settings management

### Frontend Technologies
- **Streamlit**: Interactive web application framework
- **HTML/CSS**: Custom styling and responsive design
- **JavaScript**: Enhanced UI interactions

### AI & Machine Learning
- **Groq Llama 3.3 70B**: Advanced language model for log analysis
- **Prompt Engineering**: Optimized prompts for accurate analysis
- **Natural Language Processing**: Intelligent log interpretation

### Development Tools
- **Python-dotenv**: Environment variable management
- **Pandas**: Data manipulation and analysis
- **NumPy**: Numerical computing support

## 📦 Installation

### Prerequisites
- Python 3.11 or higher
- pip package manager
- Groq API key

### Step 1: Clone the Repository
```bash
git clone <repository-url>
cd LogSense_ChatBot
```

### Step 2: Set Up Environment
```bash
# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables
Create a `.env` file in the root directory:
```env
GROQ_API_KEY="your_groq_api_key_here"
OPENAI_API_KEY="your_openai_api_key_here"  # Optional
OPENROUTER_API_KEY="your_openrouter_api_key_here"  # Optional
```

### Step 5: Verify Installation
```bash
# Test API server
python -m uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# Test Streamlit interface
streamlit run streamlit_app.py --server.port 8501 --server.address 0.0.0.0
```

## 🎯 Usage

### Web Interface (Recommended)

1. **Start** Streamlit App:
   ```bash
   streamlit run streamlit_app.py --server.port 8501 --server.address 0.0.0.0
   ```

2. **Open Browser**: Navigate to `http://localhost:8501`

3. **Choose Analysis Model**:
   - **Groq AI**: Use Llama 3.3 70B for analysis
   - **Custom Model**: Use your trained model
   - **Mock**: Fallback for testing

4. **Train Custom Model** (Optional):
   - Click "🎯 Train New Model" in sidebar
   - Use sample dataset or upload your own
   - Monitor training progress
   - Switch to custom model when complete

5. **Interact with Chatbot**:
   - Use sample log templates for quick testing
   - Paste your own log data in chat interface
   - Review analysis results and suggestions

### Command Line Training

1. **Train with Sample Data**:
   ```bash
   python train_model.py --create-sample
   ```

2. **Train with Custom Dataset**:
   ```bash
   python train_model.py --dataset /path/to/dataset.json
   ```

3. **Advanced Training Options**:
   ```bash
   python train_model.py \
     --dataset /path/to/data.json \
     --model-name my_custom_model \
     --test-size 0.3
   ```

### REST API

1. **Start** API Server:
   ```bash
   python -m uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **API Documentation**: Visit `http://localhost:8000/docs`

3. **Analyze Logs**:
   ```bash
   curl -X POST "http://localhost:8000/analyze" \
        -H "Content-Type: application/json" \
        -d '["ERROR: Database connection failed", "WARNING: High memory usage detected"]'
   ```

### Model Training

For detailed training instructions, see [TRAINING.md](TRAINING.md):

- 📊 **Dataset Preparation**: Format and labeling guidelines
- 🎯 **Training Pipeline**: Step-by-step process
- 📈 **Performance Evaluation**: Metrics and benchmarks
- 🔧 **Configuration**: Parameters and settings
- 🛠️ **Advanced Usage**: Custom datasets and fine-tuning

## 📝 Example Usage

### Sample Log Analysis

**Input Logs:**
```
ERROR: Database connection failed to postgresql://localhost:5432/myapp
WARNING: Connection timeout after 30 seconds
INFO: Retrying database connection (attempt 2/5)
ERROR: Connection refused - database server may be down
```

**Expected Analysis Output:**
- **Root Cause**: Database connectivity issues
- **Possible Reasons**: Server downtime, network problems, incorrect credentials
- **Suggested Fixes**: Check server status, verify network, review configuration

## 🔧 Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `GROQ_API_KEY` | Groq API key for Llama 3.3 model | ✅ |
| `OPENAI_API_KEY` | OpenAI API key (alternative) | ❌ |
| `OPENROUTER_API_KEY` | OpenRouter API key (alternative) | ❌ |

### Application Settings

Modify `src/config/settings.py` to customize:
- Model selection
- Vector dimensions
- Log file paths
- Analysis parameters

## 🧪 Testing

### Unit Tests
```bash
# Run tests (when implemented)
python -m pytest tests/
```

### Manual Testing
1. Use the sample log templates in the web interface
2. Test with various log formats and error types
3. Verify API endpoints using curl or Postman

## 📊 Project Structure

```
LogSense_ChatBot/
├── src/
│   ├── ai_engine/
│   │   └── analyzer.py          # AI analysis engine
│   ├── api/
│   │   └── routes.py            # FastAPI routes
│   ├── chatbot/
│   │   └── chatbot_service.py   # Business logic
│   ├── config/
│   │   └── settings.py          # Configuration management
│   └── main.py                  # FastAPI application entry
├── data/                        # Sample data files
├── streamlit_app.py            # Streamlit web interface
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables
└── README.md                   # This file
```

## 🔒 Security Considerations

- **API Key Protection**: Store API keys securely in environment variables
- **Input Validation**: Sanitize all user inputs before processing
- **Error Handling**: Avoid exposing sensitive information in error messages
- **Rate Limiting**: Implement API rate limiting for production use

## 🚀 Deployment

### Docker Deployment
```dockerfile
# Dockerfile example
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000 8501

CMD ["python", "-m", "uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Production Considerations
- Use HTTPS for secure communication
- Implement proper logging and monitoring
- Set up backup and recovery procedures
- Configure load balancing for high availability

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For issues and questions:
- Check the troubleshooting section
- Review the API documentation
- Open an issue on GitHub

## 🔮 Future Enhancements

- [ ] Support for more AI models
- [ ] Advanced log pattern recognition
- [ ] Integration with log aggregation systems
- [ ] Real-time log streaming
- [ ] Multi-language support
- [ ] Advanced analytics dashboard

---

**Built with ❤️ using Groq AI, FastAPI, and Streamlit**
