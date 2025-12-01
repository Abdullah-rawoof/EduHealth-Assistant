import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.coordinator_agent import CoordinatorAgent

load_dotenv()

app = Flask(__name__)
CORS(app)

# Initialize the main agent system
coordinator = CoordinatorAgent()

@app.route('/')
def home():
    return jsonify({
        "status": "EduHealth Assistant API is running",
        "version": "1.0.0",
        "agents": ["HealthAgent", "EducationAgent", "CoordinatorAgent"]
    })

@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        user_input = data.get('message', '')
        session_id = data.get('session_id', 'default')
        
        if not user_input:
            return jsonify({"error": "No message provided"}), 400
        
        print(f"Processing query: {user_input[:50]}...")
        
        # Process through agent system
        response = coordinator.process_query(user_input, session_id)
        
        return jsonify({
            "response": response,
            "session_id": session_id,
            "agent_type": coordinator.last_agent_used,
            "timestamp": os.times().elapsed
        })
    
    except Exception as e:
        print(f"Error processing chat: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/health-check', methods=['GET'])
def health_check():
    try:
        agent_status = coordinator.get_agent_status()
        return jsonify({
            "status": "healthy",
            "agents_loaded": agent_status,
            "gemini_configured": coordinator.model is not None,
            "session_service": "active"
        })
    except Exception as e:
        return jsonify({"status": "unhealthy", "error": str(e)}), 500

@app.route('/api/agents', methods=['GET'])
def list_agents():
    return jsonify({
        "agents": [
            {
                "name": "HealthAgent",
                "description": "Provides general health information and wellness tips",
                "capabilities": ["Symptom analysis", "Wellness tips", "BMI calculation"]
            },
            {
                "name": "EducationAgent",
                "description": "Assists with learning and educational topics",
                "capabilities": ["Concept explanations", "Study plans", "Resource recommendations"]
            },
            {
                "name": "CoordinatorAgent",
                "description": "Routes queries to appropriate specialist agents",
                "capabilities": ["Query classification", "Multi-agent coordination"]
            }
        ]
    })

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)