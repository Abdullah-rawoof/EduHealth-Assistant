import os
import asyncio
import google.generativeai as genai
from google.adk.agents import Agent
from google.adk.sessions import InMemorySessionService
from google.adk.tools import Tool
from google.adk import RunConfig
from typing import Optional
from datetime import datetime

class HealthAgent:
    def __init__(self):
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-pro')
        
        # Define health tools
        self.tools = [
            self.analyze_symptoms,
            self.provide_wellness_tips,
            self.suggest_when_to_see_doctor,
            self.calculate_bmi,
            self.get_hydration_advice
        ]
        
        self.agent = Agent(
            name="HealthAgent",
            instructions="""You are a healthcare information assistant. Your role is to:
            1. Provide GENERAL health information and wellness tips
            2. Help users understand COMMON symptoms and their POSSIBLE causes
            3. Suggest when to seek PROFESSIONAL medical help
            4. NEVER provide medical diagnoses, prescriptions, or treatment plans
            5. Always emphasize: "I AM NOT A MEDICAL PROFESSIONAL"
            6. Always recommend: "CONSULT A HEALTHCARE PROVIDER for medical advice"
            7. Maintain strict privacy - do not ask for personal health information
            8. Be empathetic, clear, and evidence-based in your responses
            9. Focus on prevention, wellness, and general health education
            
            Format responses clearly with sections and bullet points.
            Include disclaimers prominently.""",
            tools=self.tools,
            model=self.model,
        )
    
    @Tool
    def analyze_symptoms(self, symptoms: str) -> str:
        """Tool to analyze general symptoms and provide information"""
        prompt = f"""Provide GENERAL INFORMATION about these symptoms: {symptoms}
        
        DO NOT diagnose. DO NOT prescribe. DO NOT provide treatment advice.
        
        Include:
        1. POSSIBLE common causes (stress, lifestyle, common conditions)
        2. GENERAL self-care tips (rest, hydration, OTC considerations)
        3. WARNING SIGNS that require medical attention
        4. Recommended PREVENTIVE lifestyle adjustments
        5. When to see a doctor
        
        Format clearly with sections. Include disclaimer."""

        response = self.model.generate_content(prompt)
        disclaimer = "\n\n⚠️ **IMPORTANT DISCLAIMER:** I am an AI assistant, not a medical professional. This is general information only. For medical concerns, consult a healthcare provider."
        return response.text + disclaimer
    
    @Tool
    def provide_wellness_tips(self) -> str:
        """Tool to provide general wellness tips"""
        current_time = datetime.now()
        season = "winter" if current_time.month in [12, 1, 2] else \
                 "spring" if current_time.month in [3, 4, 5] else \
                 "summer" if current_time.month in [6, 7, 8] else "autumn"
        
        tips = f"""🌟 **Daily Wellness Tips ({season.capitalize()} Edition):**

**Physical Health:**
• 🚰 Stay hydrated - drink at least 8 glasses of water daily
• 🍎 Eat a balanced diet with fruits and vegetables (5 servings minimum)
• 🏃 Exercise for 30 minutes most days (mix cardio and strength)
• 😴 Get 7-9 hours of quality sleep each night
• ☀️ Get 15-30 minutes of sunlight daily for Vitamin D

**Mental Wellness:**
• 🧘 Practice mindfulness or meditation for 10 minutes daily
• 📝 Keep a gratitude journal
• 📵 Take digital detox breaks
• 🎨 Engage in creative activities
• 👥 Maintain social connections

**Preventive Care:**
• 🩺 Schedule regular health check-ups
• 💉 Stay up to date with vaccinations
• 🧼 Wash hands frequently
• 😷 Wear masks in crowded places when sick
• 🚭 Avoid smoking and limit alcohol

**{season.capitalize()}-Specific Tips:**
{self._get_seasonal_tips(season)}

💡 **Remember:** Small consistent habits lead to big health benefits!"""
        
        return tips
    
    def _get_seasonal_tips(self, season: str) -> str:
        seasonal_tips = {
            "winter": "• ❄️ Dress in layers to stay warm\n• 🌬️ Use humidifier to combat dry air\n• 🍊 Boost Vitamin C intake\n• 🧣 Protect against flu season",
            "spring": "• 🌸 Manage allergies with antihistamines\n• 🌱 Start outdoor activities gradually\n• 🍓 Enjoy seasonal fruits\n• 🧹 Spring cleaning for mental clarity",
            "summer": "• 🏖️ Use sunscreen (SPF 30+)\n• 🥤 Increase water intake in heat\n• 🦟 Use insect repellent\n• 🥗 Eat light, hydrating foods",
            "autumn": "• 🍂 Prepare for flu season\n• 🍁 Enjoy seasonal vegetables\n• 🧥 Layer clothing for changing temps\n• 💡 Use light therapy for shorter days"
        }
        return seasonal_tips.get(season, "")
    
    @Tool
    def suggest_when_to_see_doctor(self, symptoms: str) -> str:
        """Tool to suggest when medical attention is needed"""
        emergency_signs = [
            "Chest pain or pressure",
            "Difficulty breathing or shortness of breath",
            "Severe bleeding that won't stop",
            "Sudden weakness or numbness (especially on one side)",
            "Severe headache (thunderclap headache)",
            "High fever (over 103°F/39.4°C) that doesn't improve",
            "Thoughts of self-harm or suicide",
            "Sudden confusion or difficulty speaking",
            "Severe abdominal pain",
            "Uncontrolled vomiting or diarrhea",
            "Sudden vision changes",
            "Seizures or convulsions"
        ]
        
        response = f"""🩺 **When to Seek Medical Attention for: "{symptoms}"**

🚨 **SEEK EMERGENCY CARE IMMEDIATELY (Call 911/emergency services) if you experience:**
{chr(10).join([f'• {sign}' for sign in emergency_signs[:6]])}

🏥 **Visit Urgent Care or Emergency Room for:**
{chr(10).join([f'• {sign}' for sign in emergency_signs[6:]])}

📅 **Schedule a Doctor's Appointment if:**
• Symptoms persist for more than 7-10 days
• Symptoms are getting progressively worse
• You have chronic health conditions (diabetes, heart disease, etc.)
• You're pregnant or have a weakened immune system
• Symptoms interfere with daily activities
• You have concerns about medication side effects

💻 **Consider Telehealth Options for:**
• Follow-up consultations
• Medication refills
• Minor illnesses
• General health questions

📞 **Resources:**
• Emergency: 911 (US) or local emergency number
• Poison Control: 1-800-222-1222 (US)
• Crisis Hotline: 988 (US)
• Your primary care physician's office

⚠️ **REMEMBER:** When in doubt, err on the side of caution and seek professional medical advice."""
        
        return response
    
    @Tool
    def calculate_bmi(self, weight_kg: float, height_m: float) -> str:
        """Tool to calculate Body Mass Index (BMI)"""
        if weight_kg <= 0 or height_m <= 0:
            return "Error: Weight and height must be positive numbers."
        
        bmi = weight_kg / (height_m ** 2)
        
        if bmi < 18.5:
            category = "Underweight"
            advice = "Consider consulting a healthcare provider about healthy weight gain strategies."
        elif bmi < 25:
            category = "Normal weight"
            advice = "Great! Maintain your healthy lifestyle with balanced diet and regular exercise."
        elif bmi < 30:
            category = "Overweight"
            advice = "Consider lifestyle modifications like increased physical activity and balanced nutrition."
        else:
            category = "Obese"
            advice = "Consult a healthcare provider for personalized guidance on weight management."
        
        return f"""📊 **BMI Calculation Results:**

• **Your BMI:** {bmi:.1f}
• **Category:** {category}
• **Standard BMI Ranges:**
  - Underweight: < 18.5
  - Normal weight: 18.5 - 24.9
  - Overweight: 25 - 29.9
  - Obese: ≥ 30

💡 **General Advice:**
{advice}

📝 **Notes:**
• BMI is a screening tool, not a diagnostic tool
• It doesn't account for muscle mass, bone density, or body composition
• Athletes may have higher BMI due to muscle mass
• Consult a healthcare provider for comprehensive health assessment

⚖️ **Healthy Weight Range for your height ({height_m}m):**
Minimum healthy weight: {(18.5 * height_m ** 2):.1f} kg
Maximum healthy weight: {(24.9 * height_m ** 2):.1f} kg"""
    
    @Tool
    def get_hydration_advice(self, weight_kg: Optional[float] = None, activity_level: str = "moderate") -> str:
        """Tool to provide hydration advice"""
        if weight_kg:
            # Calculate based on weight: 30-35 ml per kg
            min_water = 30 * weight_kg / 1000  # Convert to liters
            max_water = 35 * weight_kg / 1000
            weight_based = f"Based on your weight ({weight_kg} kg), aim for {min_water:.1f}-{max_water:.1f} liters daily."
        else:
            weight_based = "Aim for 2-3 liters (8-12 cups) daily as a general guideline."
        
        activity_adjustments = {
            "sedentary": "Add 0.5 liters for office work",
            "moderate": "Add 1 liter for regular exercise",
            "active": "Add 1.5-2 liters for intense training",
            "athlete": "Add 2+ liters for professional sports"
        }
        
        adjustment = activity_adjustments.get(activity_level.lower(), activity_adjustments["moderate"])
        
        return f"""💧 **Hydration Guide:**

{weight_based}

🏃 **Activity Level ({activity_level}):** {adjustment}

🌡️ **Increase intake when:**
• In hot/humid weather (add 0.5-1 liter)
• At high altitudes
• When sick (fever, vomiting, diarrhea)
• During pregnancy or breastfeeding
• Consuming alcohol or caffeine

✅ **Signs of good hydration:**
• Pale yellow urine
• Regular urination (every 2-4 hours)
• Moist mouth and skin
• Good energy levels

🚨 **Signs of dehydration:**
• Dark yellow urine
• Dry mouth and skin
• Headache
• Fatigue
• Dizziness

🍶 **Tips to stay hydrated:**
1. Carry a reusable water bottle
2. Drink water with every meal
3. Set hourly reminders
4. Eat water-rich foods (cucumber, watermelon, oranges)
5. Flavor water with lemon or mint

⚠️ **Note:** Individual needs vary based on health conditions, medications, and environment. Consult a healthcare provider for personalized advice."""
    
    def process_query(self, query: str) -> str:
        """Process health-related queries"""
        try:
            session_service = InMemorySessionService()
            session = session_service.get_or_create("health_session")
            session.add_user_message(query)
            
            config = RunConfig(session=session)
            result = asyncio.run(self.agent.run(query, config))
            return result.output
        except Exception as e:
            print(f"Health agent error: {str(e)}")
            # Fallback response
            return f"""I understand you're asking about health: "{query}"

As a health information assistant, I can provide general wellness tips and information about common symptoms. However, I'm not able to process complex medical queries through the agent system at the moment.

Please remember:
• 🏥 For medical concerns, consult a healthcare professional
• 📞 In emergencies, call your local emergency number
• 💊 Never self-diagnose or self-medicate based on online information

You can ask me about:
• General wellness tips
• Healthy lifestyle habits
• Understanding common symptoms
• When to see a doctor"""