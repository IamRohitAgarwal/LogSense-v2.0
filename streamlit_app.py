import streamlit as st
import sys
import os

# Add the src directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.chatbot.chatbot_service import ChatbotService

# Initialize the chatbot service
@st.cache_resource
def load_chatbot():
    return ChatbotService()

# Initialize training components
@st.cache_resource
def load_trainer():
    from src.training.trainer import ModelTrainer
    return ModelTrainer()

# Page configuration
st.set_page_config(
    page_title="LogSense AI Chatbot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        max-width: 80%;
    }
    .user-message {
        background-color: #e3f2fd;
        margin-left: auto;
        text-align: right;
    }
    .bot-message {
        background-color: #f5f5f5;
        margin-right: auto;
    }
    .analysis-result {
        background-color: #e8f5e8;
        border-left: 4px solid #4caf50;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 0.25rem;
    }
    .stTextArea > div > div > textarea {
        font-family: 'Courier New', monospace;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'analysis_history' not in st.session_state:
    st.session_state.analysis_history = []
if 'input_text' not in st.session_state:
    st.session_state.input_text = ""
if 'model_type' not in st.session_state:
    st.session_state.model_type = "groq"  # groq, custom, mock
if 'custom_model_path' not in st.session_state:
    st.session_state.custom_model_path = "models/logsense_classifier"

# Load chatbot
chatbot = load_chatbot()

# Header
st.markdown('<h1 class="main-header">🤖 LogSense AI Chatbot</h1>', unsafe_allow_html=True)
st.markdown("---")

# Sidebar
with st.sidebar:
    st.header("� Configuration")
    
    # Model selection
    st.markdown("### 🤖 Analysis Model")
    model_type = st.selectbox(
        "Choose Analysis Model:",
        ["groq", "custom", "mock"],
        index=["groq", "custom", "mock"].index(st.session_state.model_type),
        help="Select which model to use for log analysis"
    )
    
    if model_type != st.session_state.model_type:
        st.session_state.model_type = model_type
        if model_type == "custom":
            chatbot.analyzer.switch_to_custom_model(st.session_state.custom_model_path)
        elif model_type == "groq":
            chatbot.analyzer.switch_to_groq()
        st.rerun()
    
    # Custom model settings
    if model_type == "custom":
        st.markdown("### 📂 Custom Model Settings")
        custom_path = st.text_input(
            "Model Path:",
            value=st.session_state.custom_model_path,
            help="Path to trained custom model"
        )
        
        if custom_path != st.session_state.custom_model_path:
            st.session_state.custom_model_path = custom_path
            chatbot.analyzer.switch_to_custom_model(custom_path)
            st.rerun()
        
        # Model training button
        if st.button("🎯 Train New Model", type="secondary"):
            st.session_state.show_training = True
            st.rerun()
    
    # Model info
    model_info = chatbot.analyzer.get_model_info()
    st.markdown("### 📊 Model Status")
    st.info(f"""
    **Type:** {model_info['type'].upper()}  
    **Status:** {model_info['status']}  
    **Model:** {model_info.get('model', 'N/A')}
    """)
    
    st.markdown("---")
    
    # Analysis mode
    st.markdown("### 📊 Log Analysis Options")
    
    analysis_mode = st.selectbox(
        "Analysis Mode:",
        ["Real-time Analysis", "Batch Analysis"],
        help="Choose between real-time or batch log analysis"
    )
    
    # Model info
    st.info("🔧 **Current Model:** Groq Llama 3.3 70B")
    
    # Clear chat button
    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = []
        st.session_state.analysis_history = []
        st.rerun()
    
    # Statistics
    st.markdown("### 📈 Statistics")
    st.metric("Total Analyses", len(st.session_state.analysis_history))
    st.metric("Chat Messages", len(st.session_state.messages))

# Main content area
if st.session_state.get('show_training', False):
    st.header("🎯 Model Training")
    st.markdown("Train a custom model on your own log data or use the sample dataset.")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("### 📝 Training Configuration")
        
        # Dataset option
        dataset_option = st.radio(
            "Dataset Source:",
            ["Sample Dataset", "Custom Dataset"],
            help="Choose whether to use sample data or your own dataset"
        )
        
        if dataset_option == "Custom Dataset":
            dataset_file = st.file_uploader(
                "Upload your dataset (JSON format)",
                type=['json'],
                help="Upload a JSON file with logs and labels"
            )
            
            if dataset_file:
                # Save uploaded file
                import tempfile
                with tempfile.NamedTemporaryFile(delete=False, suffix='.json') as tmp:
                    tmp.write(dataset_file.getvalue())
                    dataset_path = tmp.name
                    st.success(f"Dataset uploaded: {dataset_file.name}")
        else:
            dataset_path = None
        
        # Training parameters
        col_a, col_b = st.columns(2)
        with col_a:
            model_name = st.text_input(
                "Model Name:",
                value="logsense_classifier",
                help="Name for your trained model"
            )
        
        with col_b:
            test_size = st.slider(
                "Test Split (%):",
                min_value=10,
                max_value=50,
                value=20,
                help="Percentage of data to use for testing"
            ) / 100
        
        # Training button
        if st.button("🚀 Start Training", type="primary"):
            with st.spinner("Training model... This may take a few minutes."):
                try:
                    trainer = load_trainer()
                    results = trainer.train_pipeline(
                        dataset_path=dataset_path,
                        test_size=test_size,
                        model_name=model_name
                    )
                    
                    if 'error' in results:
                        st.error(f"Training failed: {results['error']}")
                    else:
                        st.success("🎉 Training completed successfully!")
                        
                        # Display results
                        st.markdown("### 📊 Training Results")
                        col_metrics1, col_metrics2 = st.columns(2)
                        
                        with col_metrics1:
                            st.metric("Training Samples", results['training_samples'])
                            st.metric("Testing Samples", results['testing_samples'])
                        
                        with col_metrics2:
                            if 'evaluation' in results:
                                eval_results = results['evaluation']
                                st.metric("Category Accuracy", f"{eval_results['overall_accuracy']['category']:.3f}")
                                st.metric("Severity Accuracy", f"{eval_results['overall_accuracy']['severity']:.3f}")
                        
                        # Update session state
                        st.session_state.custom_model_path = results['model_path']
                        st.session_state.model_type = "custom"
                        chatbot.analyzer.switch_to_custom_model(results['model_path'])
                        
                        # Show download button
                        st.markdown("### 💾 Model Files")
                        st.info(f"Model saved to: `{results['model_path']}")
                        
                except Exception as e:
                    st.error(f"Training error: {e}")
    
    with col2:
        st.markdown("### 📋 Dataset Format")
        st.markdown("""
        **JSON Format:**
        ```json
        {
          "logs": ["ERROR: Database failed", "WARNING: High memory"],
          "labels": [
            {
              "category": "database",
              "severity": "high",
              "root_cause": "Connection failure",
              "suggested_fixes": ["Check server", "Verify credentials"]
            }
          ]
        }
        ```
        
        **Categories:**
        - database
        - network  
        - memory
        - security
        - filesystem
        - application
        
        **Severity Levels:**
        - low, medium, high, critical
        """)
        
        st.markdown("### 💡 Tips")
        st.markdown("""
        - Start with sample dataset to test
        - More data = better accuracy
        - Balance categories for best results
        - Label consistently
        """)
    
    # Back button
    if st.button("🔙 Back to Chat"):
        st.session_state.show_training = False
        st.rerun()

else:
    # Normal chat interface
    col1, col2 = st.columns([2, 1])

with col1:
    st.header("💬 Chat Interface")
    
    # Display chat messages
    chat_container = st.container()
    with chat_container:
        for message in st.session_state.messages:
            if message["role"] == "user":
                st.markdown(f'<div class="chat-message user-message"><strong>You:</strong> {message["content"]}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="chat-message bot-message"><strong>🤖 LogSense:</strong> {message["content"]}</div>', unsafe_allow_html=True)
    
    # Chat input
    user_input = st.text_area(
        "Enter your logs or questions:",
        placeholder="Paste your system logs here or ask questions about log analysis...",
        height=150,
        value=st.session_state.input_text,
        key="chat_input"
    )
    
    # Send button
    col_send, col_clear = st.columns([1, 1])
    with col_send:
        if st.button("📤 Send", type="primary"):
            if user_input.strip():
                # Add user message to chat
                st.session_state.messages.append({"role": "user", "content": user_input})
                
                # Process the logs
                with st.spinner("🔄 Analyzing logs..."):
                    try:
                        # Parse logs (split by newlines if it's a block of text)
                        logs = [log.strip() for log in user_input.split('\n') if log.strip()]
                        
                        # Get analysis
                        analysis = chatbot.process_logs(logs)
                        
                        # Add bot response to chat
                        st.session_state.messages.append({"role": "bot", "content": analysis})
                        
                        # Add to analysis history
                        st.session_state.analysis_history.append({
                            "timestamp": pd.Timestamp.now(),
                            "logs": logs,
                            "analysis": analysis
                        })
                        
                    except Exception as e:
                        error_message = f"❌ Error analyzing logs: {str(e)}"
                        st.session_state.messages.append({"role": "bot", "content": error_message})
                
                # Clear input and rerun
                st.session_state.input_text = ""
                st.rerun()
    
    with col_clear:
        if st.button("🔄 Clear Input"):
            st.session_state.input_text = ""
            st.rerun()

with col2:
    st.header("📋 Quick Actions")
    
    # Sample log templates
    st.markdown("### 📝 Sample Logs")
    
    sample_logs = {
        "Database Error": "ERROR: Database connection failed\nERROR: Connection timeout after 30 seconds",
        "Memory Issue": "WARNING: High memory usage detected - 85%\nERROR: OutOfMemoryError in thread main",
        "Network Problem": "ERROR: Connection refused to server 192.168.1.100\nWARNING: Retrying connection (attempt 3/5)",
        "Application Crash": "ERROR: NullPointerException at line 245\nFATAL: Application terminated unexpectedly"
    }
    
    for log_type, log_content in sample_logs.items():
        if st.button(f"📋 {log_type}", key=f"sample_{log_type}"):
            st.session_state.input_text = log_content
            st.rerun()
    
    # Recent analysis history
    if st.session_state.analysis_history:
        st.markdown("### 🕐 Recent Analyses")
        
        for i, analysis in enumerate(reversed(st.session_state.analysis_history[-3:])):
            with st.expander(f"Analysis {len(st.session_state.analysis_history) - i}"):
                st.markdown("**Logs:**")
                for log in analysis["logs"][:3]:  # Show first 3 logs
                    st.code(log, language="text")
                if len(analysis["logs"]) > 3:
                    st.text(f"... and {len(analysis['logs']) - 3} more logs")
                
                st.markdown("**Analysis:**")
                st.markdown(f'<div class="analysis-result">{analysis["analysis"][:200]}...</div>', unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #666;'>"
    "🤖 LogSense AI Chatbot - Powered by Groq Llama 3.3 70B | "
    "Built with Streamlit & FastAPI"
    "</div>",
    unsafe_allow_html=True
)

# Import pandas for timestamp (add this at the top)
import pandas as pd
