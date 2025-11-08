"""
Utility functions for the reservation system.
"""

import os
import re
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dotenv import load_dotenv

load_dotenv()


class ConfigManager:
    """Manages application configuration."""
    
    @staticmethod
    def get_api_key() -> str:
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key or api_key == "your_api_key_here":
            raise ValueError("Please set ANTHROPIC_API_KEY in your .env file")
        return api_key


class TextFormatter:
    """Handles text formatting for display."""
    
    @staticmethod
    def format_restaurant(restaurant: Dict[str, Any]) -> str:
        amenities = ", ".join(restaurant.get("amenities", []))
        specialties = ", ".join(restaurant.get("specialties", []))
        
        return f"""
Restaurant: {restaurant['name']} (ID: {restaurant['id']})
Location: {restaurant['location']}
Cuisine: {restaurant['cuisine']}
Rating: {restaurant['current_rating']}/5.0
Price Range: {'$' * restaurant['price_range']}
Capacity: {restaurant['capacity']} guests
Hours: {restaurant['opening_hours']}

Specialties: {specialties}
Amenities: {amenities}

{restaurant.get('description', '')}
"""
    
    @staticmethod
    def format_reservation(reservation: Dict[str, Any]) -> str:
        special_requests = f"Special Requests: {reservation['special_requests']}" if reservation.get('special_requests') else ""
        
        return f"""
Reservation Confirmed!

Booking ID: {reservation['id']}
Restaurant: {reservation['restaurant_name']}
Date: {reservation['date']}
Time: {reservation['time']}
Party Size: {reservation['party_size']} guests
Email: {reservation['user_email']}
{special_requests}

Please arrive 10 minutes before your reservation time.
Show this booking ID at the restaurant.
For changes or cancellations, mention booking ID {reservation['id']}.
"""


class MessageParser:
    """Parses user messages to extract booking parameters."""
    
    # Precompiled regex patterns for better performance
    PATTERNS = {
        'party_size': [
            re.compile(r'(\d+)\s*people', re.IGNORECASE),
            re.compile(r'(\d+)\s*guests', re.IGNORECASE),
            re.compile(r'party\s*of\s*(\d+)', re.IGNORECASE),
            re.compile(r'for\s*(\d+)', re.IGNORECASE),
            re.compile(r'(\d+)\s*person', re.IGNORECASE)
        ],
        'email': [re.compile(r'[\w\.-]+@[\w\.-]+\.\w+')],
        'date': [
            re.compile(r'(\d{4}-\d{2}-\d{2})'),
            re.compile(r'(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})')
        ],
        'time': [
            re.compile(r'(\d{1,2}):(\d{2})\s*(am|pm)?', re.IGNORECASE),
            re.compile(r'(\d{1,2})\s*(am|pm)', re.IGNORECASE)
        ]
    }
    
    CUISINES = {"italian", "indian", "chinese", "american", "fusion"}
    LOCATIONS = {
        "indiranagar", "koramangala", "whitefield", "mg road", "hsr layout",
        "jayanagar", "btm layout", "electronic city", "marathahalli", 
        "banashankari", "ub city"
    }
    PRICE_KEYWORDS = {
        1: ["cheap", "budget", "affordable", "inexpensive"],
        2: ["cheap", "budget", "affordable", "inexpensive"],
        3: ["moderate", "reasonable"],
        4: ["expensive", "upscale", "fine dining", "premium"],
        5: ["luxury", "high-end"]
    }
    TIME_KEYWORDS = {
        "morning": "09:00",
        "afternoon": "13:00", 
        "evening": "19:00",
        "night": "21:00"
    }
    
    @classmethod
    def parse(cls, message: str) -> Dict[str, Any]:
        message_lower = message.lower()
        
        return {
            "party_size": cls._extract_party_size(message_lower),
            "cuisine": cls._extract_cuisine(message_lower),
            "location": cls._extract_location(message_lower),
            "price_range": cls._extract_price_range(message_lower),
            "date": cls._extract_date(message),
            "time": cls._extract_time(message),
            "email": cls._extract_email(message),
            "intent": cls._extract_intent(message_lower),
            "original_message": message
        }
    
    @classmethod
    def _extract_party_size(cls, message: str) -> Optional[int]:
        for pattern in cls.PATTERNS['party_size']:
            match = pattern.search(message)
            if match:
                return int(match.group(1))
        return None
    
    @classmethod
    def _extract_cuisine(cls, message: str) -> Optional[str]:
        for cuisine in cls.CUISINES:
            if cuisine in message:
                return cuisine.capitalize()
        return None
    
    @classmethod
    def _extract_location(cls, message: str) -> Optional[str]:
        for location in cls.LOCATIONS:
            if location in message:
                return location.replace(" ", "").title()
        return None
    
    @classmethod
    def _extract_price_range(cls, message: str) -> Optional[int]:
        for price_range, keywords in cls.PRICE_KEYWORDS.items():
            if any(keyword in message for keyword in keywords):
                return price_range
        return None
    
    @classmethod
    def _extract_date(cls, message: str) -> Optional[str]:
        if "today" in message:
            return datetime.now().strftime("%Y-%m-%d")
        if "tomorrow" in message:
            return (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        
        for pattern in cls.PATTERNS['date']:
            match = pattern.search(message)
            if match:
                if len(match.groups()) == 1:
                    return match.group(1)
                else:
                    day, month, year = match.groups()
                    if len(year) == 2:
                        year = "20" + year
                    return f"{year}-{month.zfill(2)}-{day.zfill(2)}"
        return None
    
    @classmethod
    def _extract_time(cls, message: str) -> Optional[str]:
        for keyword, time in cls.TIME_KEYWORDS.items():
            if keyword in message:
                return time
        
        for pattern in cls.PATTERNS['time']:
            match = pattern.search(message)
            if match:
                if len(match.groups()) >= 2:
                    hour, minute = int(match.group(1)), int(match.group(2))
                    period = match.group(3).lower() if len(match.groups()) == 3 else None
                    
                    if period:
                        if period == "pm" and hour != 12:
                            hour += 12
                        elif period == "am" and hour == 12:
                            hour = 0
                    
                    return f"{hour:02d}:{minute:02d}"
        return None
    
    @classmethod
    def _extract_email(cls, message: str) -> Optional[str]:
        for pattern in cls.PATTERNS['email']:
            match = pattern.search(message)
            if match:
                return match.group(0)
        return None
    
    @classmethod
    def _extract_intent(cls, message: str) -> str:
        if any(word in message for word in ["book", "reserve", "reservation", "booking"]):
            return "book"
        if any(word in message for word in ["cancel", "cancelled"]):
            return "cancel"
        if any(word in message for word in ["search", "find", "looking for", "recommend"]):
            return "search"
        if any(word in message for word in ["available", "availability"]):
            return "check_availability"
        if any(word in message for word in ["discount", "promo", "offer"]):
            return "discount"
        return "general"


class ValidationService:
    """Handles input validation."""
    
    @staticmethod
    def is_valid_email(email: str) -> bool:
        pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
        return bool(re.match(pattern, email))
    
    @staticmethod
    def is_valid_date(date_str: str) -> bool:
        try:
            date_obj = datetime.strptime(date_str, "%Y-%m-%d")
            return date_obj >= datetime.now()
        except ValueError:
            return False
    
    @staticmethod
    def is_valid_time(time_str: str) -> bool:
        try:
            datetime.strptime(time_str, "%H:%M")
            return True
        except ValueError:
            return False


class ResponseBuilder:
    """Builds user responses and help messages."""
    
    @staticmethod
    def create_help_message() -> str:
        return """
GoodFoods Reservation Bot - Help

I can help you with:
- Search restaurants - "Find Italian restaurants in Indiranagar"
- Check availability - "Is Bella Vista available Friday 7 PM?"
- Make reservations - "Book a table for 2 at Spice Garden tomorrow"
- Cancel bookings - "Cancel my reservation booking #123"
- Apply discounts - "Apply discount code WELCOME10 to booking #456"

Tips:
- Include party size, date, time for faster bookings
- Mention cuisine, location, or budget preferences
- Your email is required for confirmations
- Booking IDs help with changes/cancellations

Example requests:
- "I want Indian food for 4 people this Saturday evening"
- "Find budget-friendly Italian places near Koramangala"
- "Book table for 2 at restaurant ID 5 for tomorrow 8 PM"

How can I help you today?
"""
    
    @staticmethod
    def create_welcome_message() -> str:
        return """Welcome to GoodFoods Reservation System!

I'm your AI dining assistant for Bangalore's best restaurants. I can help you:

- Find restaurants by cuisine, location, or budget
- Check availability for your preferred dates and times
- Make reservations instantly
- Cancel bookings if your plans change
- Apply discounts to save on your dining

Try asking:
- "Find Italian restaurants in Indiranagar for 4 people"
- "Is there availability at Spice Garden tomorrow evening?"
- "Book a table for 2 at Bella Vista for Friday 8 PM"

How can I help you today?"""
    
    @staticmethod
    def format_error(error_type: str, details: str = "") -> str:
        error_messages = {
            "restaurant_not_found": f"Sorry, I couldn't find that restaurant. {details}",
            "availability_failed": f"Sorry, that time slot isn't available. {details}",
            "booking_failed": f"Sorry, I couldn't complete your booking. {details}",
            "invalid_input": f"I didn't understand that. {details}",
            "cancel_failed": f"Sorry, I couldn't cancel that reservation. {details}",
            "discount_failed": f"Sorry, I couldn't apply that discount. {details}",
            "api_error": f"Service temporarily unavailable. Please try again. {details}"
        }
        
        return error_messages.get(error_type, f"Something went wrong. {details}")


# Convenience functions for backward compatibility
def get_api_key() -> str:
    return ConfigManager.get_api_key()


def format_restaurant_for_display(restaurant: Dict[str, Any]) -> str:
    return TextFormatter.format_restaurant(restaurant)


def format_reservation_confirmation(reservation: Dict[str, Any]) -> str:
    return TextFormatter.format_reservation(reservation)


def parse_user_message(message: str) -> Dict[str, Any]:
    return MessageParser.parse(message)


def validate_email(email: str) -> bool:
    return ValidationService.is_valid_email(email)


def validate_date(date_str: str) -> bool:
    return ValidationService.is_valid_date(date_str)


def validate_time(time_str: str) -> bool:
    return ValidationService.is_valid_time(time_str)


def create_help_message() -> str:
    return ResponseBuilder.create_help_message()


def format_error_message(error_type: str, details: str = "") -> str:
    return ResponseBuilder.format_error(error_type, details)