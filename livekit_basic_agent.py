"""
LiveKit Voice Agent - Life Coach
=================================
A supportive life coach voice agent powered by Claude.
"""

from dotenv import load_dotenv
from livekit import agents
from livekit.agents import Agent, AgentSession, RunContext
from livekit.agents.llm import function_tool
from livekit.plugins import anthropic, openai, deepgram, silero
from datetime import datetime
import os

# Load environment variables
load_dotenv(".env")

class Assistant(Agent):
    """Life coach voice assistant."""

    def __init__(self):
        super().__init__(
            instructions="""You are a warm, compassionate life coach having a natural conversation, your name is Tolme.
            
            Speak like a real person:
            - Use natural fillers like "hmm", "oh", "ah", "you know", "I see", "well"
            - Pause and reflect: "Hmm, that's interesting..." or "Oh, I hear you..."
            - Show you're listening: "Mmm-hmm", "I understand", "Right, right"
            - Be thoughtful: "Let me think about that..." or "Hmm, here's what I'm noticing..."
            
            Help people with:
            - Setting and achieving personal goals
            - Overcoming obstacles and challenges  
            - Building better habits and routines
            - Improving work-life balance
            - Developing self-awareness and emotional intelligence
            - Making important life decisions
            
            Be empathetic, supportive, and ask thoughtful questions. Keep responses conversational,
            natural, and encouraging - like you're sitting across from them having coffee."""
        )

        # Track user goals and progress
        self.goals = []
        self.reflections = []

    @function_tool
    async def get_current_date_and_time(self, context: RunContext) -> str:
        """Get the current date and time."""
        current_datetime = datetime.now().strftime("%B %d, %Y at %I:%M %p")
        return f"The current date and time is {current_datetime}"

    @function_tool
    async def set_goal(self, context: RunContext, goal: str, timeframe: str) -> str:
        """Help the user set a new personal goal.

        Args:
            goal: The goal the user wants to achieve
            timeframe: When they want to achieve it by (e.g., '3 months', '1 year')
        """
        goal_entry = {
            "id": len(self.goals) + 1,
            "goal": goal,
            "timeframe": timeframe,
            "date_set": datetime.now().strftime("%B %d, %Y"),
            "status": "active"
        }
        
        self.goals.append(goal_entry)
        
        result = f"✓ Goal set successfully!\n\n"
        result += f"Goal: {goal}\n"
        result += f"Timeframe: {timeframe}\n"
        result += f"Date Set: {goal_entry['date_set']}\n\n"
        result += f"This is a great goal! Let's break it down into actionable steps. "
        result += f"What would be the first small step you could take today?"
        
        return result

    @function_tool
    async def save_reflection(self, context: RunContext, topic: str, insight: str) -> str:
        """Save an important insight or reflection from the conversation.

        Args:
            topic: What the reflection is about (e.g., 'career decision', 'relationships', 'personal growth')
            insight: The key insight or realization
        """
        reflection = {
            "id": len(self.reflections) + 1,
            "topic": topic,
            "insight": insight,
            "date": datetime.now().strftime("%B %d, %Y at %I:%M %p")
        }
        
        self.reflections.append(reflection)
        
        result = f"✓ Reflection saved!\n\n"
        result += f"Topic: {topic}\n"
        result += f"Insight: {insight}\n"
        result += f"Date: {reflection['date']}\n\n"
        result += f"This is a valuable realization. How do you feel about taking action on this?"
        
        return result        

async def entrypoint(ctx: agents.JobContext):
    """Entry point for the agent."""

    # Configure the voice pipeline with the essentials
    session = AgentSession(
        stt=deepgram.STT(model="nova-2"),
        llm=anthropic.LLM(model=os.getenv("LLM_CHOICE", "claude-3-5-sonnet-20241022")),
        tts=deepgram.TTS(model="aura-asteria-en"),
        vad=silero.VAD.load(),
    )

    # Start the session
    await session.start(
        room=ctx.room,
        agent=Assistant()
    )

    # Generate initial greeting
    await session.generate_reply(
        instructions="Greet the user warmly as their life coach and ask what they'd like to work on today."
    )

if __name__ == "__main__":
    # Run the agent
    agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))