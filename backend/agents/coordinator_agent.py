import os
import asyncio
import google.generativeai as genai
from google.adk.agents import Agent
from google.adk.sessions import InMemorySessionService
from google.adk.tools import Tool
from google.adk import RunConfig

class CoordinatorAgent:
    """Orchestrates multi-agent system for education and healthcare"""
    
    def __init__(self):
        # Initialize Gemini
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-pro')
        
        # Initialize session management
        self.session_service = InMemorySessionService()
        
        # Initialize specialized agents
        from .health_agent import HealthAgent
        from .education_agent import EducationAgent
        
        self.health_agent = HealthAgent()
        self.education_agent = EducationAgent()
        
        # Initialize coordinator agent with ADK
        self.coordinator = Agent(
            name="CoordinatorAgent",
            instructions="""You are a coordinator agent that routes queries to appropriate specialists.
            Analyze the user's query and determine if it's about:
            1. Healthcare/medical/wellness - route to Health Agent
            2. Education/learning/tutoring - route to Education Agent
            3. Both - gather information from both agents and synthesize
            
            Health keywords: health, medical, doctor, symptom, pain, fever, headache, 
            wellness, exercise, diet, sleep, medication, treatment, hospital
            
            Education keywords: learn, study, education, school, teacher, student, 
            course, tutorial, homework, math, science, history, language, exam
            
            For health queries, always emphasize: "I am not a medical professional. 
            Consult a healthcare provider for medical advice."
            
            For education queries, provide clear, structured explanations.
            
            If unsure, route to both agents and synthesize responses.""",
            tools=[self.route_to_specialist],
            model=self.model,
        )
        
        self.last_agent_used = "CoordinatorAgent"
    
    def route_to_specialist(self, query: str) -> str:
        """Tool to route queries to appropriate agent"""
        query_lower = query.lower()
        
        # Health-related keywords
        health_keywords = [
            'health', 'medical', 'doctor', 'symptom', 'pain', 'fever', 
            'headache', 'wellness', 'exercise', 'diet', 'sleep', 'medicine',
            'treatment', 'hospital', 'clinic', 'patient', 'illness', 'disease',
            'cough', 'cold', 'flu', 'infection', 'vaccine', 'vaccination'
        ]
        
        # Education-related keywords
        education_keywords = [
            'learn', 'study', 'education', 'school', 'teacher', 'student',
            'course', 'tutorial', 'homework', 'math', 'science', 'history',
            'language', 'exam', 'test', 'quiz', 'assignment', 'project',
            'research', 'paper', 'essay', 'thesis', 'degree', 'university',
            'college', 'class', 'lesson', 'curriculum', 'syllabus'
        ]
        
        health_match = sum(1 for keyword in health_keywords if keyword in query_lower)
        education_match = sum(1 for keyword in education_keywords if keyword in query_lower)
        
        print(f"Health match score: {health_match}, Education match score: {education_match}")
        
        if health_match > education_match:
            self.last_agent_used = "HealthAgent"
            return self.health_agent.process_query(query)
        
        elif education_match > health_match:
            self.last_agent_used = "EducationAgent"
            return self.education_agent.process_query(query)
        
        elif health_match == education_match and health_match > 0:
            # Both topics present
            self.last_agent_used = "MultiAgent"
            health_response = self.health_agent.process_query(query)
            education_response = self.education_agent.process_query(query)
            
            return f"""**Coordinated Response from Health and Education Agents:**

📚 **Educational Perspective:**
{education_response}

🏥 **Health Perspective:**
{health_response}

💡 **Integrated Advice:**
I've provided both educational context and health considerations for your query. 
Remember that for specific medical concerns, always consult a healthcare professional."""
        
        else:
            # General query
            self.last_agent_used = "CoordinatorAgent"
            return """I can help you with both health and education topics. 

Please let me know if you have questions about:
• **Health & Wellness**: Symptoms, exercise, diet, sleep, general health information
• **Education & Learning**: Study techniques, subject explanations, learning resources

What would you like to know about?"""
    
    def process_query(self, query: str, session_id: str = "default") -> str:
        """Main method to process user queries"""
        # Get or create session
        session = self.session_service.get_or_create(session_id)
        
        # Add to session memory
        session.add_user_message(query)
        
        try:
            # Process through coordinator agent
            config = RunConfig(session=session)
            result = asyncio.run(self.coordinator.run(query, config))
            
            # Store agent response
            session.add_agent_message(result.output)
            
            return result.output
            
        except Exception as e:
            # Fallback to direct routing if ADK fails
            print(f"ADK processing failed, using direct routing: {str(e)}")
            return self.route_to_specialist(query)
    
    def get_agent_status(self):
        """Get status of all agents"""
        return {
            "coordinator": "active",
            "health_agent": "active",
            "education_agent": "active",
            "session_service": "active",
            "gemini_model": "gemini-pro"
        }