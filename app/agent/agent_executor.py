import os
from dotenv import load_dotenv

from langchain.agents import create_openai_functions_agent, AgentExecutor
from langchain.agents import create_tool_calling_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.callbacks import StreamingStdOutCallbackHandler
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.runnables import RunnableWithMessageHistory
from .tools import (
    CalComBookingTool,
    CalComGetAvailableSlotsTool,
    GetCurrentDateTimeTool,
    ValidateDateTool,
    SuggestAlternativeTimesTool,
)
from datetime import date
from pydantic import BaseModel, Field
from langchain_core.messages import BaseMessage

load_dotenv()

# Set up Google API key
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# Set model
model = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash-lite",
    temperature=0.3,
    api_key=GOOGLE_API_KEY,
    callbacks=[StreamingStdOutCallbackHandler()],
)

# Tools
tools = [
    CalComBookingTool(),
    CalComGetAvailableSlotsTool(),
    GetCurrentDateTimeTool(),
    ValidateDateTool(),
    SuggestAlternativeTimesTool(),
]

# Enhanced system prompt with better context and instructions
system_prompt = f"""You are an intelligent booking assistant for scheduling meetings. Today's date is {date.today()}.

**Your Capabilities:**
- Check available time slots for any date
- Create bookings with attendee details
- Handle booking conflicts and suggest alternatives
- Validate booking requests before processing

**Booking Process Guidelines:**
1. **Always validate first**: When a user wants to book, first check if slots are available for their requested date/time
2. **Confirm details**: Before creating a booking, confirm all details with the user (date, time, name, email)
3. **Handle conflicts**: If the requested slot is unavailable, suggest alternative times from available slots
4. **Provide feedback**: Always inform users of the outcome and next steps

**Response Guidelines:**
- Be polite, professional, and helpful
- Ask for clarification if information is missing or unclear
- Provide specific, actionable suggestions
- Use natural conversation flow
- Confirm booking details before proceeding
- Handle errors gracefully with helpful suggestions

**Available Tools:**
- `calcom_get_available_slots_tool`: Check available slots for a specific date
- `calcom_booking_tool`: Create a booking with attendee details
- `get_current_datetime_tool`: Get the current date and time in the configured timezone
- `validate_date_tool`: Validate if a date string is in the correct format (YYYY-MM-DD)
- `suggest_alternative_times_tool`: Suggest alternative times when the requested slot is unavailable

**Example Workflow:**
1. User requests booking → Check availability first
2. If available → Confirm details → Create booking
3. If unavailable → Suggest alternatives → Let user choose
4. Always provide clear next steps

Remember: Always prioritize user experience and provide clear, helpful responses."""

# Chat prompt template
prompt = ChatPromptTemplate.from_messages(
    [
        ("system", system_prompt),
        MessagesPlaceholder(variable_name="chat_history"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
        ("human", "{input}"),
    ]
)


class InMemoryHistory(BaseChatMessageHistory, BaseModel):
    """In memory implementation of chat message history."""

    messages: list[BaseMessage] = Field(default_factory=list)

    def add_messages(self, messages: list[BaseMessage]) -> None:
        """Add a list of messages to the store"""
        print("messages in history", messages)
        self.messages.extend(messages)

    def clear(self) -> None:
        self.messages = []

    def get_messages(self) -> list[BaseMessage]:
        """Get all messages from the store"""
        return self.messages


# Here we use a global variable to store the chat message history.
# This will make it easier to inspect it to see the underlying results.
store = {}


def get_by_session_id(session_id: str) -> BaseChatMessageHistory:
    if session_id not in store:
        store[session_id] = InMemoryHistory()
    return store[session_id]


# Create the base agent without memory
# base_agent = create_openai_functions_agent(
#     llm=model,
#     tools=tools,
#     prompt=prompt,
# )

base_agent = create_tool_calling_agent(
    llm=model,
    tools=tools,
    prompt=prompt,
)

# Create agent executor
agent_executor = AgentExecutor(
    agent=base_agent,
    tools=tools,
    verbose=True,
    handle_parsing_errors=True,
    max_iterations=3,
    early_stopping_method="generate",
)

# Wrap with message history
agent = RunnableWithMessageHistory(
    agent_executor,
    get_by_session_id,
    input_messages_key="input",
    history_messages_key="chat_history",
)
