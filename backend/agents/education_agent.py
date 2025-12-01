import os
import asyncio
import google.generativeai as genai
from google.adk.agents import Agent
from google.adk.sessions import InMemorySessionService
from google.adk.tools import Tool
from google.adk import RunConfig
from typing import Optional
import random

class EducationAgent:
    def __init__(self):
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-pro')
        
        self.tools = [
            self.explain_concept,
            self.create_study_plan,
            self.suggest_learning_resources,
            self.breakdown_complex_topic,
            self.provide_study_techniques
        ]
        
        self.agent = Agent(
            name="EducationAgent",
            instructions="""You are an educational assistant agent. Your role is to:
            1. Explain educational concepts in simple, clear terms
            2. Create personalized, realistic study plans
            3. Suggest diverse learning resources and strategies
            4. Help with homework guidance and research techniques
            5. Adapt explanations to different learning levels and styles
            6. Encourage curiosity, critical thinking, and lifelong learning
            7. Provide practical, actionable advice
            8. Use analogies, examples, and visual descriptions
            9. Break down complex topics into manageable parts
            10. Be patient, supportive, and encouraging
            
            Format responses with clear structure, use emojis for visual appeal,
            and always include practical next steps.""",
            tools=self.tools,
            model=self.model,
        )
    
    @Tool
    def explain_concept(self, concept: str, level: str = "beginner") -> str:
        """Tool to explain educational concepts at different levels"""
        level_descriptions = {
            "beginner": "a complete novice with no prior knowledge",
            "intermediate": "someone with basic understanding",
            "advanced": "someone with substantial background knowledge"
        }
        
        target_level = level_descriptions.get(level.lower(), level_descriptions["beginner"])
        
        prompt = f"""Explain the concept of '{concept}' for {target_level}.

Structure your explanation as follows:

1. **🎯 Core Idea (One Sentence):** The absolute essence
2. **🔍 Simple Definition:** In plain language
3. **💡 Key Analogy:** A relatable comparison
4. **📚 Real-World Example:** Practical application
5. **🧩 Components/Key Elements:** Break it down
6. **🤔 Common Misconceptions:** What people often get wrong
7. **🚀 Why It Matters:** Practical importance
8. **🔗 Related Concepts:** What to explore next

Use engaging language, emojis for visual breaks, and make it memorable.
Assume no prior jargon knowledge for beginner level."""

        response = self.model.generate_content(prompt)
        return response.text
    
    @Tool
    def create_study_plan(self, topic: str, hours_per_week: int = 5, weeks: int = 4, 
                         learning_style: str = "balanced") -> str:
        """Tool to create personalized study plans"""
        
        # Define study techniques based on learning style
        techniques = {
            "visual": ["Mind maps", "Diagrams", "Color coding", "Video tutorials", "Flashcards with images"],
            "auditory": ["Recorded lectures", "Discussion groups", "Teaching others", "Podcasts", "Verbal repetition"],
            "kinesthetic": ["Hands-on projects", "Role playing", "Building models", "Walking while studying", "Practical exercises"],
            "reading": ["Detailed notes", "Textbook reading", "Article summaries", "Writing essays", "Creating outlines"],
            "balanced": ["Mix of all techniques", "Varied approaches", "Regular switching", "Multi-modal learning"]
        }
        
        style_tech = techniques.get(learning_style.lower(), techniques["balanced"])
        
        plan = f"""📚 **Personalized Study Plan for: {topic}**
        
🎯 **Learning Objectives:**
• Master fundamental concepts of {topic}
• Apply knowledge to practical scenarios
• Develop problem-solving skills
• Build a foundation for advanced study

⏰ **Schedule:** {weeks} weeks × {hours_per_week} hours/week = {weeks * hours_per_week} total hours
🎨 **Learning Style:** {learning_style.capitalize()}

---

**📅 Weekly Breakdown:**

"""
        
        # Generate weekly plans
        weekly_themes = [
            "Foundation & Fundamentals",
            "Core Concepts & Principles",
            "Application & Practice",
            "Integration & Mastery"
        ]
        
        for week in range(1, min(weeks, 5)):  # Cap at 4 weeks for display
            theme = weekly_themes[week-1] if week <= len(weekly_themes) else f"Advanced Week {week}"
            
            plan += f"""**Week {week}: {theme}** ({hours_per_week} hours)
• **Concept Learning** ({hours_per_week//2} hours): Study core materials
• **Active Practice** ({hours_per_week//3} hours): {random.choice(style_tech)}
• **Review & Assessment** ({hours_per_week//6} hours): Self-testing and reflection
• **Project/Application** ({hours_per_week//6} hours): Practical application

"""
        
        plan += f"""
---

**🎯 {learning_style.capitalize()} Learning Techniques:**
{chr(10).join([f'• {tech}' for tech in style_tech[:3]])}

**✅ Weekly Checklist:**
✓ Complete all readings and video lessons
✓ Practice with exercises/problems
✓ Join or create study group discussion
✓ Teach concept to someone else
✓ Self-assess with quizzes

**📊 Progress Tracking:**
• Daily: 15-minute review of previous day
• Weekly: Concept map of week's learning
• Bi-weekly: Practice test or project
• Monthly: Comprehensive review

**💡 Pro Tips:**
1. **Pomodoro Technique:** 25min study, 5min break
2. **Spaced Repetition:** Review material at increasing intervals
3. **Interleaving:** Mix different topics in one session
4. **Active Recall:** Test yourself without looking at notes
5. **Elaboration:** Explain concepts in your own words

**🔄 Adjust as Needed:**
• Increase/decrease hours based on progress
• Focus more on challenging areas
• Celebrate small victories!
• Stay consistent rather than perfect

**🎓 Remember:** The goal is understanding, not just completion. Quality over quantity!"""
        
        return plan
    
    @Tool
    def suggest_learning_resources(self, topic: str, resource_type: str = "all", 
                                 cost_preference: str = "free") -> str:
        """Tool to suggest learning resources"""
        
        # Categorized resources
        resource_categories = {
            "free": {
                "platforms": [
                    ("Khan Academy", "Comprehensive K-12 and college subjects"),
                    ("Coursera (free audit)", "University courses from top institutions"),
                    ("edX", "MIT, Harvard, and other university courses"),
                    ("YouTube Education", "Countless tutorials and lectures"),
                    ("MIT OpenCourseWare", "Complete MIT course materials")
                ],
                "interactive": [
                    ("freeCodeCamp", "Coding and web development"),
                    ("Codecademy (free tier)", "Interactive coding lessons"),
                    ("Brilliant.org (free problems)", "Math and science puzzles"),
                    ("Duolingo", "Language learning"),
                    ("Google Digital Garage", "Digital skills")
                ]
            },
            "paid": {
                "platforms": [
                    ("Udemy", "Affordable course marketplace"),
                    ("LinkedIn Learning", "Professional skill development"),
                    ("Skillshare", "Creative and practical skills"),
                    ("MasterClass", "Learn from experts and celebrities"),
                    ("Pluralsight", "Tech and creative professional training")
                ],
                "tools": [
                    ("Notion", "All-in-one workspace for notes and planning"),
                    ("Anki", "Spaced repetition flashcard system"),
                    ("Wolfram Alpha", "Computational knowledge engine"),
                    ("Grammarly", "Writing assistant"),
                    ("Miro", "Visual collaboration whiteboard")
                ]
            }
        }
        
        # Select resources based on cost preference
        selected_resources = resource_categories.get(cost_preference.lower(), resource_categories["free"])
        
        response = f"""📚 **Learning Resources for: {topic}**
        
💰 **Cost Preference:** {cost_preference.capitalize()} resources

---

**🎯 Top {cost_preference.capitalize()} Platforms:**
"""
        
        for platform, description in selected_resources["platforms"][:5]:
            response += f"• **{platform}**: {description}\n"
        
        response += f"""
**🛠️ Interactive Learning Tools:**
"""
        
        for tool, description in selected_resources.get("interactive", [])[:5]:
            response += f"• **{tool}**: {description}\n"
        
        response += f"""
---

**🔍 Specific Resource Suggestions for {topic}:**
1. **Search YouTube** for: "{topic} tutorial for beginners"
2. **Check Coursera/edX** for university courses on {topic}
3. **Visit GitHub** for open-source {topic} projects and code examples
4. **Explore Medium** for articles and tutorials on {topic}
5. **Join Reddit** communities: r/learn{topic.replace(' ', '')}, r/{topic} 

**📖 Recommended Learning Path:**
1. **Start with overview** (YouTube/Introduction articles)
2. **Follow structured course** (Coursera/edX/Khan Academy)
3. **Practice actively** (Projects, exercises, coding challenges)
4. **Join community** (Forums, Discord, study groups)
5. **Build portfolio** (GitHub, blog, personal projects)

**💡 Resource Selection Tips:**
• **Check reviews and ratings** before committing
• **Start with free resources** before investing money
• **Look for updated content** (especially in tech fields)
• **Consider your learning style** (video vs. text vs. interactive)
• **Mix multiple resources** for balanced perspective

**🎯 Effective Resource Use:**
1. **Set specific goals** for each resource
2. **Schedule regular learning sessions**
3. **Apply knowledge immediately**
4. **Teach others what you learn**
5. **Review and iterate** based on progress

**🌟 Remember:** The best resource is the one you actually use consistently!"""
        
        return response
    
    @Tool  
    def breakdown_complex_topic(self, topic: str) -> str:
        """Tool to break down complex topics into manageable parts"""
        prompt = f"""Break down the complex topic '{topic}' into a learning pathway.

Provide:
1. **Prerequisites**: What you need to know first
2. **Core Components**: 5-7 main elements to master
3. **Learning Sequence**: Optimal order to learn them
4. **Time Estimates**: Realistic time for each component
5. **Milestones**: Clear signs of progress
6. **Common Pitfalls**: Where learners typically struggle
7. **Success Metrics**: How to know you've mastered it

Use a tree or pyramid structure visually in text."""
        
        response = self.model.generate_content(prompt)
        return response.text
    
    @Tool
    def provide_study_techniques(self, subject: Optional[str] = None) -> str:
        """Tool to provide study techniques"""
        techniques = [
            ("Active Recall", "Test yourself without notes. Close the book and write/speak what you remember."),
            ("Spaced Repetition", "Review material at increasing intervals (1 day, 3 days, 1 week, etc.)."),
            ("Interleaving", "Mix different topics/subjects in a single study session."),
            ("Elaboration", "Explain concepts in your own words, make connections to existing knowledge."),
            ("Concrete Examples", "Find specific examples for abstract concepts."),
            ("Dual Coding", "Combine verbal and visual information (words + diagrams)."),
            ("Self-Explanation", "Explain steps and reasoning as you solve problems."),
            ("Practice Testing", "Use quizzes, flashcards, and practice exams."),
            ("Feynman Technique", "Teach the concept to a child or imaginary student."),
            ("Pomodoro Method", "25 minutes focused study, 5 minute break."),
            ("SQ3R Method", "Survey, Question, Read, Recite, Review."),
            ("Leitner System", "Flashcard system with spaced repetition boxes."),
            ("Mind Mapping", "Visual diagrams showing relationships between concepts."),
            ("Cornell Note-Taking", "Divide notes into cues, notes, and summary sections.")
        ]
        
        subject_specific = ""
        if subject:
            subject_tech = {
                "math": ["Practice Testing", "Self-Explanation", "Concrete Examples", "Interleaving"],
                "science": ["Dual Coding", "Elaboration", "Feynman Technique", "Mind Mapping"],
                "language": ["Spaced Repetition", "Active Recall", "Practice Testing", "Concrete Examples"],
                "history": ["Cornell Notes", "Elaboration", "Mind Mapping", "SQ3R Method"],
                "programming": ["Practice Testing", "Self-Explanation", "Concrete Examples", "Dual Coding"]
            }
            
            if subject.lower() in subject_tech:
                subject_specific = f"\n**🎯 Best for {subject.capitalize()}:**\n" + \
                                 "\n".join([f"• {tech}" for tech in subject_tech[subject.lower()]])
        
        response = f"""🧠 **Evidence-Based Study Techniques**

**Top Techniques (Backed by Research):**\n"""
        
        for i, (tech, desc) in enumerate(techniques[:8], 1):
            response += f"{i}. **{tech}**: {desc}\n"
        
        response += f"""
{subject_specific}

**📊 Effectiveness Ranking:**
1. **Practice Testing** (High impact)
2. **Distributed Practice** (Spaced repetition)
3. **Interleaved Practice**
4. **Elaborative Interrogation**
5. **Self-Explanation**

**🔄 How to Combine Techniques:**
**Morning Session:** Pomodoro + Active Recall
**Afternoon:** Spaced Repetition + Dual Coding  
**Evening:** Practice Testing + Self-Explanation

**📝 Implementation Plan:**
1. **Choose 2-3 techniques** to start
2. **Apply consistently** for 2 weeks
3. **Track effectiveness** in a study journal
4. **Adjust based on results**
5. **Add new techniques gradually**

**⏰ Time Management:**
• **Deep Work Blocks:** 90-120 minute focused sessions
• **Breaks:** 5-15 minutes between sessions
• **Weekly Review:** 1-2 hours to plan next week
• **Buffer Time:** 20% extra time for unexpected delays

**🧪 Experiment Framework:**
1. **Baseline:** Current study method effectiveness
2. **Intervention:** Apply new technique for 2 weeks
3. **Measurement:** Test scores, comprehension, retention
4. **Analysis:** What worked, what didn't
5. **Iteration:** Refine and try again

**💡 Pro Tips:**
• **Study in different locations** to strengthen memory
• **Get enough sleep** (critical for memory consolidation)
• **Teach someone else** within 24 hours of learning
• **Connect new knowledge** to personal experiences
• **Use multiple senses** (read aloud, draw diagrams, act it out)

**🎯 Remember:** The best technique is the one that works FOR YOU!"""
        
        return response
    
    def process_query(self, query: str) -> str:
        """Process education-related queries"""
        try:
            session_service = InMemorySessionService()
            session = session_service.get_or_create("education_session")
            session.add_user_message(query)
            
            config = RunConfig(session=session)
            result = asyncio.run(self.agent.run(query, config))
            return result.output
        except Exception as e:
            print(f"Education agent error: {str(e)}")
            # Fallback response
            return f"""I understand you're asking about education: "{query}"

As an educational assistant, I can help with:
• 📚 Concept explanations at different levels
• 📅 Personalized study plans and schedules
• 🛠️ Learning resources and tool recommendations
• 🧠 Evidence-based study techniques
• 🎯 Learning strategy development

For the most accurate and detailed assistance, please rephrase your question or ask about:
- Explaining a specific concept
- Creating a study plan
- Finding learning resources
- Improving study habits

Remember: Learning is a journey! 🌟"""