"""
Main Flask Application for Llama FAQ Chatbot
"""

from flask import Flask, render_template, request, jsonify
import json
import logging
from datetime import datetime
import os
from pathlib import Path
import sys
import time

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

from src.config.settings import PATHS, LOGGING_CONFIG, RAG_CONFIG
from src.data.faq_database import get_faq_by_category, get_all_faqs, search_faqs as faq_search
from src.models.llama_model import LlamaModel
from src.utils.faq_matcher import FAQMatcher
from src.rag import Retriever, ingest_corpus

# Configure logging
logging.basicConfig(
    level=getattr(logging, LOGGING_CONFIG["log_level"]),
    format=LOGGING_CONFIG["log_format"],
    handlers=[
        logging.FileHandler(LOGGING_CONFIG["log_file"]),
        logging.StreamHandler()
    ]
)

app = Flask(__name__)
app.config['SECRET_KEY'] = 'llama-faq-chatbot-2024'

# Initialize components
llama_model = LlamaModel()
faq_matcher = FAQMatcher()
retriever = Retriever()

@app.route('/')
def index():
    """Render the main chat interface"""
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chat messages and return responses"""
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({'error': 'Empty message'}), 400
        
        # Build retrieval-augmented context from dataset (prefer RAG if available)
        retrieved_contexts = retriever.query(user_message, top_k=RAG_CONFIG["top_k"]) if retriever.is_ready() else []
        context_block = "\n\n---\n".join(retrieved_contexts) if retrieved_contexts else ""

        if context_block:
            # Use Llama model with strict system-style instruction and retrieved context
            system_instruction = (
                "You are a domain FAQ assistant. Answer ONLY using the provided context. "
                "If the answer is not present in the context, reply: 'I don't know based on the provided documents.'\n\n"
            )
            context_prefix = f"Context:\n{context_block}\n\n" if context_block else ""
            prompt_context = f"{system_instruction}{context_prefix}User question: "
            response = llama_model.generate_response(user_message, prompt_context)
            source = "RAG+Llama"
            confidence = 0.9  # strong signal when using retrieved context
        else:
            # No dataset context retrieved; fall back to FAQ then model
            all_faqs = get_all_faqs()
            best_match, score = faq_matcher.find_best_match(user_message, all_faqs)
            if best_match and score > 0.6:
                response = best_match['answer']
                source = "FAQ Database"
                confidence = score
            else:
                system_instruction = (
                    "You are a domain FAQ assistant. If the context is empty, say 'I don't know based on the provided documents.'\n\n"
                )
                prompt_context = f"{system_instruction}User question: "
                response = llama_model.generate_response(user_message, prompt_context)
                source = "Llama Model"
                confidence = 0.2
        
        # Log the conversation
        log_conversation(user_message, response, source, confidence)
        
        return jsonify({
            'response': response,
            'timestamp': datetime.now().isoformat(),
            'confidence': confidence,
            'source': source
        })
    
    except Exception as e:
        logging.error(f"Chat error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/faq/<category>')
def get_faqs_by_category(category):
    """Get FAQs by category"""
    try:
        faqs = get_faq_by_category(category.lower())
        return jsonify({'faqs': faqs, 'category': category})
    except Exception as e:
        logging.error(f"FAQ category error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/search', methods=['POST'])
def search_faqs_route():
    """Search FAQs by query"""
    try:
        data = request.get_json()
        query = data.get('query', '').strip()
        category = data.get('category', None)
        
        if not query:
            return jsonify({'error': 'Empty query'}), 400
        
        results = faq_search(query, category)
        return jsonify({'results': results, 'query': query})
    except Exception as e:
        logging.error(f"Search error: {str(e)}")
        return jsonify({'error': str(e)}), 500
@app.route('/api/ingest', methods=['POST'])
def ingest_endpoint():
    """Trigger dataset ingestion to rebuild the FAISS index from data/knowledge"""
    try:
        count = ingest_corpus()
        # reload retriever
        global retriever
        retriever = Retriever()
        return jsonify({"status": "ok", "chunks_indexed": int(count)})
    except Exception as e:
        logging.error(f"Ingestion error: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/model-info')
def model_info():
    """Get model information"""
    try:
        info = llama_model.get_model_info()
        return jsonify(info)
    except Exception as e:
        logging.error(f"Model info error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'model_loaded': llama_model.is_loaded(),
        'retriever_ready': retriever.is_ready()
    })

def log_conversation(user_message, bot_response, source, confidence):
    """Log conversations for analysis"""
    log_entry = {
        'timestamp': datetime.now().isoformat(),
        'user_message': user_message,
        'bot_response': bot_response,
        'source': source,
        'confidence': confidence
    }
    
    # Ensure logs directory exists
    os.makedirs(PATHS['logs'], exist_ok=True)
    
    # Append to daily log file
    log_file = PATHS['logs'] / f"conversations_{datetime.now().strftime('%Y-%m-%d')}.json"
    
    try:
        with open(log_file, 'a') as f:
            f.write(json.dumps(log_entry) + '\n')
    except Exception as e:
        logging.error(f"Logging error: {e}")

def evaluate_metrics(system, queries, ground_truth):
    """Quantitative results: precision, accuracy, latency."""
    correct = 0
    total = len(queries)
    latencies = []
    for q, gt in zip(queries, ground_truth):
        start = time.time()
        response = system.retrieve(q)
        latency = time.time() - start
        latencies.append(latency)
        if response == gt:
            correct += 1
    precision = correct / total
    avg_latency = sum(latencies) / total
    print(f"Precision: {precision:.2f}, Avg Latency: {avg_latency:.3f}s")

def show_sample_outputs(system):
    """More sample outputs: diverse queries and edge cases."""
    samples = [
        "What is the capital of France?",
        "2 + 2 = ?",
        "",  # Edge case: empty query
        "asdkjhasd",  # Edge case: gibberish
        "Tell me a joke."
    ]
    for q in samples:
        print(f"Query: {q}\nResponse: {system.retrieve(q)}\n")

def compare_with_baseline(system, baseline, queries):
    """Comparison studies: benchmark against baseline."""
    for q in queries:
        sys_resp = system.retrieve(q)
        base_resp = baseline.retrieve(q)
        print(f"Query: {q}\nSystem: {sys_resp}\nBaseline: {base_resp}\n")

def error_analysis(system, queries, ground_truth):
    """Error analysis: show failure cases and handling."""
    for q, gt in zip(queries, ground_truth):
        resp = system.retrieve(q)
        if resp != gt:
            print(f"FAIL: Query: {q}\nExpected: {gt}\nGot: {resp}\n")

def collect_user_feedback():
    """User testing: collect feedback from end-users."""
    feedback = []
    print("Enter your feedback (type 'done' to finish):")
    while True:
        fb = input("Feedback: ")
        if fb.lower() == 'done':
            break
        feedback.append(fb)
    print("Collected Feedback:", feedback)

if __name__ == '__main__':
    print("🚀 Starting Llama FAQ Chatbot Server...")
    print("📊 Loading FAQ database...")
    print("🤖 Initializing Llama model...")
    llama_model.load_model()
    # Try load or build index if knowledge files exist
    if not retriever.is_ready():
        try:
            knowledge_dir = PATHS['knowledge']
            has_files = any(knowledge_dir.rglob('*'))
            if has_files:
                print("📥 Building FAISS index from data/knowledge...")
                try:
                    ingest_corpus()
                except Exception as e:
                    print(f"Ingest failed: {e}")
                retriever = Retriever()
            else:
                print("📥 No dataset found in data/knowledge. POST /api/ingest after adding files.")
        except Exception:
            pass
    print("✅ Server ready!")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
