# AI-Powered Meeting Booking Assistant

An intelligent chatbot assistant built with FastAPI, LangChain, and Google's Gemini AI that helps users schedule meetings through Cal.com integration. The assistant can check availability, create bookings, handle conflicts, and suggest alternative times.

## 🚀 Features

- **Smart Meeting Scheduling**: AI-powered conversation flow for booking meetings
- **Availability Checking**: Real-time slot availability checking for any date
- **Automatic Booking**: Create meetings with attendee details
- **Conflict Resolution**: Handle booking conflicts and suggest alternatives
- **Date Validation**: Ensure valid dates and times before processing
- **Session Management**: Maintain conversation context across chat sessions
- **Timezone Support**: Configured for Asia/Kolkata timezone with UTC conversion

## 🏗️ Architecture

The project follows a modular architecture with clear separation of concerns:

```
app/
├── main.py              # FastAPI application entry point
├── agent/
│   ├── agent_executor.py    # LangChain agent setup and configuration
│   ├── tools.py             # Custom tools for booking operations
│   └── booking.py           # Cal.com API integration
└── data/                   # Data storage directory
```

## 🛠️ Technology Stack

- **Backend Framework**: FastAPI
- **AI Framework**: LangChain with Google Gemini 2.0 Flash Lite
- **API Integration**: Cal.com REST API
- **Language**: Python 3.11+
- **Dependencies**: See `requirements.txt` for complete list

## 📋 Prerequisites

- Python 3.11 or higher
- Cal.com account with API access
- Google AI API key for Gemini
- Git

## 🔧 Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd chatbot
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv langchain
   source langchain/Scripts/activate  # On Windows
   # or
   source langchain/bin/activate      # On Unix/MacOS
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   Create a `.env` file in the root directory:
   ```env
   GOOGLE_API_KEY=your_google_ai_api_key_here
   CAL_API_KEY=your_cal_com_api_key_here
   ```

## 🚀 Usage

### Starting the Application

1. **Activate the virtual environment** (if not already active)
   ```bash
   source langchain/Scripts/activate  # Windows
   # or
   source langchain/bin/activate      # Unix/MacOS
   ```

2. **Run the FastAPI server**
   ```bash
   cd app
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

3. **Access the application**
   - API Documentation: http://localhost:8000/docs
   - Main endpoint: http://localhost:8000/
   - Chat endpoint: http://localhost:8000/chat

### API Endpoints

#### `GET /`
- **Description**: Health check endpoint
- **Response**: `{"message": "Hello, World!"}`

#### `POST /chat`
- **Description**: Chat with the AI booking assistant
- **Request Body**:
  ```json
  {
    "message": "I'd like to book a meeting for tomorrow at 2 PM",
    "session_id": "user123"
  }
  ```
- **Response**: AI-generated response with booking assistance

### Example Usage

```bash
# Check available slots
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What slots are available for 2024-12-25?",
    "session_id": "user123"
  }'

# Book a meeting
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Book a meeting for 2024-12-25 at 14:00 for John Doe (john@example.com)",
    "session_id": "user123"
  }'
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `GOOGLE_API_KEY` | Google AI API key for Gemini model | Yes |
| `CAL_API_KEY` | Cal.com API key for booking operations | Yes |

### Cal.com Configuration

The system is configured to work with:
- **Event Type ID**: 2829358
- **Timezone**: Asia/Kolkata
- **Language**: English
- **Minimum Advance Time**: 1 hour

## 🧠 AI Agent Capabilities

The AI assistant is equipped with several specialized tools:

1. **CalComBookingTool**: Creates bookings with attendee details
2. **CalComGetAvailableSlotsTool**: Checks available time slots for dates
3. **GetCurrentDateTimeTool**: Provides current date/time in configured timezone
4. **ValidateDateTool**: Validates date format and ensures future dates
5. **SuggestAlternativeTimesTool**: Suggests alternatives when slots are unavailable

### Agent Behavior

The AI agent follows a structured workflow:
1. **Validation First**: Always validates requests before processing
2. **Availability Check**: Checks slot availability before booking
3. **Conflict Resolution**: Suggests alternatives when conflicts arise
4. **Clear Communication**: Provides specific, actionable responses
5. **Error Handling**: Gracefully handles errors with helpful suggestions

## 📁 Project Structure

```
chatbot/
├── app/
│   ├── main.py                 # FastAPI application
│   ├── agent/
│   │   ├── agent_executor.py   # LangChain agent setup
│   │   ├── tools.py            # Custom tools implementation
│   │   └── booking.py          # Cal.com API integration
│   └── data/                   # Data storage
├── langchain/                  # Virtual environment
├── requirements.txt            # Python dependencies
└── README.md                  # This file
```

## 🔒 Security Features

- Environment variable-based configuration
- Input validation for all user inputs
- Rate limiting with exponential backoff
- Secure API key management
- Input sanitization and validation

## 🚨 Error Handling

The system includes comprehensive error handling:
- **API Rate Limiting**: Automatic retry with exponential backoff
- **Input Validation**: Comprehensive validation of dates, times, and emails
- **API Errors**: Graceful handling of Cal.com API errors
- **Network Issues**: Retry mechanisms for transient failures

## 🧪 Testing

To test the system:

1. Ensure all environment variables are set
2. Start the FastAPI server
3. Use the interactive API documentation at `/docs`
4. Test various scenarios:
   - Valid booking requests
   - Invalid dates/times
   - Unavailable slots
   - Conflict resolution

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Check the API documentation at `/docs`
- Review the error logs in the console
- Ensure all environment variables are properly configured
- Verify Cal.com API access and permissions

## 🔮 Future Enhancements

Potential improvements for future versions:
- Multi-timezone support
- Calendar integration
- Recurring meeting support
- Email notifications
- Webhook support
- Admin dashboard
- Analytics and reporting 