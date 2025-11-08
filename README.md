# GoodFoods Restaurant Reservation System

An AI-powered restaurant reservation system for GoodFoods chain in Bangalore, built with Streamlit and Claude API. Features intelligent restaurant search, real-time availability checking, and seamless booking management - all without using LangChain.

## 🌟 Features

- **Smart Restaurant Search**: Filter by cuisine, location, price range, and party size
- **Real-time Availability**: Check table availability for specific dates and times
- **Instant Bookings**: Create reservations with confirmation details
- **Booking Management**: Cancel or modify existing reservations
- **Discount System**: Apply promotional codes to save on dining
- **Natural Conversations**: AI agent understands complex requests and preferences
- **Multi-turn Conversations**: Context retention for smooth interactions

## 🏗️ Architecture

```
goodfoods-reservation/
├── main.py              # Streamlit frontend application
├── agent.py             # Claude API agent with tool calling
├── tools.py             # Core reservation system tools
├── utils.py             # Helper functions and utilities
├── requirements.txt     # Python dependencies
├── .env                # Environment variables
└── data/
    ├── restaurants.json # 50 restaurants database
    └── reservations.json # Booking storage
```

## 🛠️ Technology Stack

- **Frontend**: Streamlit (Web UI)
- **AI/LLM**: Claude 3.5 Sonnet via Anthropic API
- **Tool Calling**: Built from scratch (no LangChain)
- **Database**: JSON-based storage
- **Language**: Python 3.8+

## 🚀 Quick Start

### 1. Clone and Setup

```bash
cd "reservation system"
pip install -r requirements.txt
```

### 2. Configure API Key

Edit the `.env` file and add your Claude API key:

```env
ANTHROPIC_API_KEY=your_actual_api_key_here
```

### 3. Run the Application

```bash
streamlit run main.py
```

The app will open in your browser at `http://localhost:8501`

## 📋 Available Restaurants

The system includes 50 restaurants across Bangalore with:

- **5 Cuisines**: Italian, Indian, Chinese, American, Fusion
- **11 Locations**: Indiranagar, Koramangala, Whitefield, MG Road, HSR Layout, Jayanagar, BTM Layout, Electronic City, Marathahalli, Banashankari, Ub City
- **Varied Price Ranges**: Budget ($$) to Luxury ($$$$$)
- **Capacity Range**: 30-150 guests
- **Ratings**: 3.8-4.8 stars
- **Amenities**: Outdoor seating, valet parking, live music, etc.

## 💬 How to Use

### Restaurant Search Examples:
- "Find Italian restaurants in Indiranagar for 4 people"
- "Show me budget-friendly Indian places near Koramangala"
- "Looking for Chinese restaurants with good ratings"

### Booking Examples:
- "Book table for 2 at Bella Vista tomorrow 8 PM, email: john@email.com"
- "I want to reserve a table for 6 people this Friday evening at Spice Garden"
- "Check availability at Dragon Palace for Saturday 7 PM"

### Management Examples:
- "Cancel my reservation booking #123"
- "Apply discount code WELCOME10 to booking #456"

## 🔧 Available Tools

The AI agent can use 6 core tools:

1. **search_restaurants** - Find restaurants matching criteria
2. **get_restaurant_details** - Get detailed restaurant information
3. **check_availability** - Check table availability
4. **create_reservation** - Make new bookings
5. **cancel_reservation** - Cancel existing bookings
6. **apply_discount** - Apply promotional codes

## 🎯 Discount Codes

- `WELCOME10` - 10% off (Welcome discount)
- `FIRST15` - 15% off (First time booking)
- `HAPPY20` - 20% off (Happy hour special)
- `LOYALTY25` - 25% off (Loyalty reward)
- `SPECIAL30` - 30% off (Special promotion)

## 📊 Features Demonstration

### Natural Language Understanding
The agent can understand:
- **Intent extraction**: Booking, searching, cancelling
- **Entity recognition**: Dates, times, party sizes, locations
- **Preference matching**: Budget, cuisine, ambiance preferences
- **Context handling**: Multi-turn conversations with memory

### Smart Recommendations
- Sort restaurants by rating and relevance
- Suggest alternatives when requested slots are unavailable
- Provide personalized recommendations based on preferences
- Handle edge cases like overcapacity and past dates

### Robust Booking System
- Real-time availability checking
- Automatic capacity management (60% occupancy limit)
- Email validation and confirmation
- Booking ID generation and tracking
- Cancellation with date validation

## 🔒 Security Features

- **Input Validation**: All user inputs are validated and sanitized
- **Email Verification**: Proper email format validation
- **Date Validation**: Prevents past date bookings
- **Rate Limiting**: Built-in capacity limits prevent overbooking
- **Error Handling**: Comprehensive error messages and recovery

## 🧪 Testing Scenarios

### Basic Flow:
1. User: "Find Italian restaurants for 4 people in Indiranagar"
2. Bot: Shows list of Italian restaurants with capacity and ratings
3. User: "Book table at restaurant 1 for tomorrow 7 PM, email: test@email.com"
4. Bot: Confirms reservation with booking details

### Edge Cases:
- **No Availability**: Suggests alternative times
- **Invalid Email**: Requests valid email format
- **Past Dates**: Prevents booking for past dates
- **Large Parties**: Checks restaurant capacity limits
- **Unknown Restaurants**: Provides helpful error messages

## 🔧 Development Notes

### No LangChain Implementation
This system implements tool calling from scratch:
- Direct Claude API integration
- Custom tool execution loop
- Manual conversation state management
- Custom prompt engineering

### Database Design
- JSON-based storage for simplicity
- Restaurant data: Fixed dataset of 50 restaurants
- Reservation data: Dynamic storage with auto-incrementing IDs
- Capacity management: 60% limit per time slot

### Frontend Design
- Streamlit chat interface with custom styling
- Real-time message display
- Tool execution transparency
- Quick action buttons for common tasks
- Responsive layout for various screen sizes

## 📈 Scalability Considerations

### Current Limitations:
- JSON storage (suitable for demo/small-scale)
- In-memory reservation management
- Single-user conversation tracking

### Production Enhancements:
- PostgreSQL or MongoDB for data persistence
- Redis for caching and session management
- Multi-user support with proper authentication
- Load balancing for high traffic
- SMS integration for confirmations

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📞 Support

For issues or questions:
- Check the help section in the app
- Review the conversation examples above
- Ensure your Claude API key is properly configured

## 📄 License

This project is for demonstration purposes. Please ensure compliance with:
- Anthropic API terms of service
- Local restaurant reservation regulations
- Data privacy requirements

---

**Built with ❤️ using Claude AI and Streamlit**