from google.adk.tools import Tool, StructuredTool
from pydantic import BaseModel, Field
from typing import Optional
import requests
from datetime import datetime

class BMIInput(BaseModel):
    weight_kg: float = Field(description="Weight in kilograms", gt=0)
    height_m: float = Field(description="Height in meters", gt=0)

class ExerciseInput(BaseModel):
    age: int = Field(description="Age in years", ge=1, le=120)
    fitness_level: str = Field(description="Fitness level: beginner, intermediate, advanced")
    goals: Optional[str] = Field(None, description="Fitness goals: weight loss, muscle gain, endurance, general health")

class HealthTools:
    
    @StructuredTool(BMIInput)
    def calculate_bmi_tool(weight_kg: float, height_m: float) -> str:
        """Calculate Body Mass Index (BMI) with detailed analysis"""
        bmi = weight_kg / (height_m ** 2)
        
        if bmi < 16:
            category = "Severely Underweight"
            risk = "High health risk"
            advice = "Consult healthcare provider immediately"
        elif bmi < 18.5:
            category = "Underweight"
            risk = "Moderate health risk"
            advice = "Consider nutritional counseling"
        elif bmi < 25:
            category = "Normal Weight"
            risk = "Low health risk"
            advice = "Maintain healthy lifestyle"
        elif bmi < 30:
            category = "Overweight"
            risk = "Moderate health risk"
            advice = "Consider lifestyle modifications"
        elif bmi < 35:
            category = "Obese Class I"
            risk = "High health risk"
            advice = "Consult healthcare provider"
        elif bmi < 40:
            category = "Obese Class II"
            risk = "Very high health risk"
            advice = "Urgent medical consultation recommended"
        else:
            category = "Obese Class III"
            risk = "Extremely high health risk"
            advice = "Immediate medical attention needed"
        
        # Calculate healthy weight range
        min_healthy = 18.5 * (height_m ** 2)
        max_healthy = 24.9 * (height_m ** 2)
        
        return f"""📊 **BMI Analysis Report**

**Your Measurements:**
• Weight: {weight_kg:.1f} kg
• Height: {height_m:.2f} m
• BMI: {bmi:.1f}

**Classification:**
• Category: {category}
• Risk Level: {risk}

**Healthy Weight Range for your height:**
• Minimum healthy weight: {min_healthy:.1f} kg
• Maximum healthy weight: {max_healthy:.1f} kg
• Your current range: {'Within' if min_healthy <= weight_kg <= max_healthy else 'Outside'} healthy range

**Recommendations:**
{advice}

**Important Notes:**
• BMI is a screening tool, not diagnostic
• Doesn't account for muscle mass, bone density, or body composition
• Athletes may have higher BMI due to muscle
• Consult healthcare provider for comprehensive assessment

**Next Steps:**
1. Discuss results with healthcare provider
2. Consider body composition analysis
3. Focus on overall health, not just weight
4. Consider nutrition and exercise counseling"""

    @StructuredTool(ExerciseInput)
    def get_exercise_recommendations(age: int, fitness_level: str = "beginner", 
                                   goals: Optional[str] = None) -> str:
        """Get personalized exercise recommendations based on age and fitness level"""
        
        # Age-based considerations
        if age < 18:
            age_group = "Teenager"
            considerations = "Focus on skill development, avoid heavy weights, prioritize safety"
        elif age < 40:
            age_group = "Young Adult"
            considerations = "Build foundation, focus on consistency, prevent injuries"
        elif age < 60:
            age_group = "Middle Age"
            considerations = "Joint protection, flexibility, maintain muscle mass"
        else:
            age_group = "Senior"
            considerations = "Balance training, low-impact exercises, fall prevention"
        
        # Fitness level recommendations
        recommendations = {
            "beginner": {
                "frequency": "3-4 times per week",
                "duration": "20-30 minutes per session",
                "intensity": "Light to moderate (can talk while exercising)",
                "types": [
                    "Walking or brisk walking",
                    "Bodyweight exercises (squats, push-ups against wall)",
                    "Stretching and mobility work",
                    "Light resistance training with bands",
                    "Beginner yoga or tai chi"
                ],
                "progression": "Increase duration by 5 minutes every 2 weeks"
            },
            "intermediate": {
                "frequency": "4-5 times per week",
                "duration": "30-45 minutes per session",
                "intensity": "Moderate (somewhat hard to talk)",
                "types": [
                    "Jogging or running intervals",
                    "Strength training with weights (2-3 times/week)",
                    "Circuit training",
                    "Swimming or cycling",
                    "Intermediate yoga or Pilates"
                ],
                "progression": "Increase intensity or add new exercises monthly"
            },
            "advanced": {
                "frequency": "5-6 times per week",
                "duration": "45-60 minutes per session",
                "intensity": "Hard (difficult to talk)",
                "types": [
                    "High-intensity interval training (HIIT)",
                    "Heavy strength training (3-4 times/week)",
                    "Sports-specific training",
                    "Advanced calisthenics",
                    "Competitive sports training"
                ],
                "progression": "Periodized training with recovery weeks"
            }
        }
        
        level_data = recommendations.get(fitness_level.lower(), recommendations["beginner"])
        
        # Goal-specific additions
        goal_specific = ""
        if goals:
            goal_tips = {
                "weight loss": "• Focus on cardio (60-70% of workout time)\n• Include strength training to preserve muscle\n• Create calorie deficit through diet and exercise",
                "muscle gain": "• Prioritize strength training (4-5 times/week)\n• Progressive overload principle\n• Ensure adequate protein intake and recovery",
                "endurance": "• Long duration cardio sessions\n• Interval training for speed\n• Cross-training to prevent overuse",
                "general health": "• Balanced mix of cardio, strength, and flexibility\n• Consistency over intensity\n• Enjoyable activities for sustainability"
            }
            if goals.lower() in goal_tips:
                goal_specific = f"\n**🎯 {goals.title()} Focus:**\n{goal_tips[goals.lower()]}"
        
        return f"""🏃 **Personalized Exercise Plan**

**Demographics:**
• Age: {age} years ({age_group})
• Fitness Level: {fitness_level.capitalize()}
• Goals: {goals or 'General Health and Fitness'}

**Age Considerations:**
{considerations}

**📅 Weekly Schedule ({level_data['frequency']}):**
• Cardio: 2-3 sessions ({level_data['duration']} each)
• Strength: 2 sessions (full body or split)
• Flexibility: Daily stretching (10-15 minutes)
• Rest: 1-2 days active recovery or complete rest

**💪 Recommended Exercises:**
{chr(10).join([f'• {ex}' for ex in level_data['types']])}

**📈 Progression Plan:**
{level_data['progression']}
{goal_specific}

**⚡ Intensity Guidelines:**
• Warm-up: 5-10 minutes light activity
• Main session: {level_data['intensity']}
• Cool-down: 5-10 minutes stretching
• Rate of Perceived Exertion (RPE): Aim for {5 if fitness_level == 'beginner' else 7 if fitness_level == 'intermediate' else 8}/10

**🩺 Safety First:**
• Consult doctor before starting new exercise program
• Stop if you feel pain (not to be confused with discomfort)
• Stay hydrated before, during, and after exercise
• Use proper form to prevent injuries
• Listen to your body - rest when needed

**📊 Progress Tracking:**
• Weekly: Consistency (days exercised)
• Monthly: Performance improvements
• Quarterly: Fitness assessments
• Annually: Health markers and goals review

**💡 Exercise Psychology:**
• Find activities you enjoy
• Exercise with friends or groups
• Set SMART goals (Specific, Measurable, Achievable, Relevant, Time-bound)
• Celebrate small victories
• Be patient - results take time

**🔄 Sample {fitness_level.capitalize()} Workout Week:**
**Monday:** Cardio ({level_data['duration']})
**Tuesday:** Strength Training
**Wednesday:** Active Recovery (walking, stretching)
**Thursday:** Cardio + Core
**Friday:** Strength Training
**Saturday:** Fun Activity (sports, hiking, dancing)
**Sunday:** Rest or gentle stretching

**Remember:** The best exercise is the one you'll do consistently!"""