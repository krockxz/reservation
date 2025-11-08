"""
Claude API agent with clean architecture and proper error handling.
"""

import anthropic
import json
from typing import Dict, List, Any, Optional
from utils import get_api_key, parse_user_message, format_restaurant_for_display, format_reservation_confirmation, create_help_message, format_error_message
from tools import (
    search_restaurants, get_restaurant_details, check_availability,
    create_reservation, cancel_reservation, apply_discount
)


class ToolRegistry:
    """Registry for available tools."""
    
    TOOLS = [
        {
            "name": "search_restaurants",
            "description": "Search for restaurants matching user criteria like cuisine, location, party size, price range",
            "input_schema": {
                "type": "object",
                "properties": {
                    "cuisine": {
                        "type": "string",
                        "description": "Type of cuisine (Italian, Indian, Chinese, American, Fusion)"
                    },
                    "party_size": {
                        "type": "integer",
                        "description": "Number of people in the dining party"
                    },
                    "location": {
                        "type": "string",
                        "description": "Bangalore area/neighborhood (Indiranagar, Koramangala, Whitefield, etc.)"
                    },
                    "price_range": {
                        "type": "integer",
                        "description": "Price range from 1 (budget) to 5 (luxury)"
                    },
                    "capacity_min": {
                        "type": "integer",
                        "description": "Minimum restaurant capacity required"
                    }
                }
            }
        },
        {
            "name": "get_restaurant_details",
            "description": "Get detailed information about a specific restaurant using its ID",
            "input_schema": {
                "type": "object",
                "properties": {
                    "restaurant_id": {
                        "type": "integer",
                        "description": "The unique ID of the restaurant"
                    }
                },
                "required": ["restaurant_id"]
            }
        },
        {
            "name": "check_availability",
            "description": "Check if a restaurant has available tables for a specific date and time",
            "input_schema": {
                "type": "object",
                "properties": {
                    "restaurant_id": {
                        "type": "integer",
                        "description": "The unique ID of the restaurant"
                    },
                    "date": {
                        "type": "string",
                        "description": "Date in YYYY-MM-DD format (e.g., 2024-01-15)"
                    },
                    "time": {
                        "type": "string",
                        "description": "Time in HH:MM format (e.g., 19:00)"
                    },
                    "party_size": {
                        "type": "integer",
                        "description": "Number of guests"
                    }
                },
                "required": ["restaurant_id", "date", "time", "party_size"]
            }
        },
        {
            "name": "create_reservation",
            "description": "Create a new restaurant reservation",
            "input_schema": {
                "type": "object",
                "properties": {
                    "restaurant_id": {
                        "type": "integer",
                        "description": "The unique ID of the restaurant"
                    },
                    "date": {
                        "type": "string",
                        "description": "Date in YYYY-MM-DD format"
                    },
                    "time": {
                        "type": "string",
                        "description": "Time in HH:MM format"
                    },
                    "party_size": {
                        "type": "integer",
                        "description": "Number of guests"
                    },
                    "user_email": {
                        "type": "string",
                        "description": "User's email address for confirmation"
                    },
                    "special_requests": {
                        "type": "string",
                        "description": "Any special requests (dietary, seating, etc.)"
                    }
                },
                "required": ["restaurant_id", "date", "time", "party_size", "user_email"]
            }
        },
        {
            "name": "cancel_reservation",
            "description": "Cancel an existing reservation",
            "input_schema": {
                "type": "object",
                "properties": {
                    "reservation_id": {
                        "type": "integer",
                        "description": "The unique reservation ID to cancel"
                    }
                },
                "required": ["reservation_id"]
            }
        },
        {
            "name": "apply_discount",
            "description": "Apply a discount code to an existing reservation",
            "input_schema": {
                "type": "object",
                "properties": {
                    "reservation_id": {
                        "type": "integer",
                        "description": "The unique reservation ID"
                    },
                    "discount_code": {
                        "type": "string",
                        "description": "The discount code to apply"
                    }
                },
                "required": ["reservation_id", "discount_code"]
            }
        }
    ]


class ToolExecutor:
    """Handles tool execution and result formatting."""
    
    @staticmethod
    def execute(tool_name: str, tool_input: Dict[str, Any]) -> Dict[str, Any]:
        try:
            tool_map = {
                "search_restaurants": lambda: search_restaurants(**tool_input),
                "get_restaurant_details": lambda: get_restaurant_details(**tool_input),
                "check_availability": lambda: check_availability(**tool_input),
                "create_reservation": lambda: create_reservation(**tool_input),
                "cancel_reservation": lambda: cancel_reservation(**tool_input),
                "apply_discount": lambda: apply_discount(**tool_input)
            }
            
            if tool_name not in tool_map:
                return {"error": f"Unknown tool: {tool_name}"}
            
            result = tool_map[tool_name]()
            
            # Format results for better display
            if tool_name == "search_restaurants" and result["restaurants"]:
                formatted_results = "\n".join([
                    f"{i+1}. {format_restaurant_for_display(rest)}"
                    for i, rest in enumerate(result["restaurants"])
                ])
                result["formatted_results"] = formatted_results
            elif tool_name == "get_restaurant_details" and result.get("restaurant"):
                result["formatted_details"] = format_restaurant_for_display(result["restaurant"])
            elif tool_name == "create_reservation" and result.get("reservation"):
                result["formatted_confirmation"] = format_reservation_confirmation(result["reservation"])
            
            return result
            
        except Exception as e:
            return {"error": f"Tool execution failed: {str(e)}"}


class MessageProcessor:
    """Processes messages and handles conversation flow."""
    
    SYSTEM_PROMPT = """You are a helpful and friendly restaurant reservation assistant for GoodFoods, a restaurant chain in Bangalore.

Your role is to help users:
1. Search for restaurants based on their preferences (cuisine, location, price range, party size)
2. Check availability at specific restaurants for desired dates and times
3. Make restaurant reservations
4. Cancel existing reservations
5. Apply discount codes

Guidelines for your responses:
- Be conversational and friendly, but concise (keep responses under 150 words when possible)
- Ask clarifying questions when needed to understand user preferences
- When showing restaurant results, display them as a numbered list with key details
- Always ask for email address before making reservations
- Provide clear confirmation with booking details when reservations are made
- If user requests can't be fulfilled, suggest alternatives
- Be helpful and accommodating within reasonable bounds

Available cuisines: Italian, Indian, Chinese, American, Fusion
Bangalore locations: Indiranagar, Koramangala, Whitefield, MG Road, HSR Layout, Jayanagar, BTM Layout, Electronic City, Marathahalli, Banashankari, Ub City

When users say "today" or "tomorrow", convert to proper date format.
When users mention times like "evening" or "night", use reasonable defaults (19:00 for evening, 21:00 for night).

Always be helpful and try to fulfill user requests. If you need more information, ask specific questions."""
    
    @staticmethod
    def prepare_messages(user_message: str, conversation_history: Optional[List[Dict]] = None) -> List[Dict]:
        messages = []
        
        if conversation_history:
            messages.extend(conversation_history)
        
        parsed_info = parse_user_message(user_message)
        enhanced_message = f"User message: {user_message}\n\nParsed information: {json.dumps(parsed_info, indent=2)}"
        
        messages.append({"role": "user", "content": enhanced_message})
        return messages
    
    @staticmethod
    def extract_response_text(response) -> str:
        if not response.content:
            return ""
        
        text_parts = []
        for content_block in response.content:
            if content_block.type == "text":
                text_parts.append(content_block.text)
        
        return "".join(text_parts)


class ClaudeAPIClient:
    """Handles Claude API communication with proper error handling."""
    
    def __init__(self, api_key: str):
        self.client = anthropic.Anthropic(api_key=api_key)
    
    def create_message(self, messages: List[Dict], tools: List[Dict]) -> Any:
        try:
            return self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=1024,
                tools=tools,
                system=MessageProcessor.SYSTEM_PROMPT,
                messages=messages
            )
        except Exception as e:
            raise Exception(f"Claude API call failed: {str(e)}")
    
    def handle_tool_calls(self, response, messages: List[Dict], tools: List[Dict]) -> tuple[List[Dict], Any]:
        tool_results = []
        
        while response.stop_reason == "tool_use":
            # Add assistant message
            messages.append({"role": "assistant", "content": response.content})
            
            # Process each tool use
            for content_block in response.content:
                if content_block.type == "tool_use":
                    tool_name = content_block.name
                    tool_input = content_block.input
                    tool_id = content_block.id
                    
                    # Execute tool
                    tool_result = ToolExecutor.execute(tool_name, tool_input)
                    tool_results.append({
                        "tool_name": tool_name,
                        "input": tool_input,
                        "result": tool_result
                    })
                    
                    # Add tool result to messages
                    messages.append({
                        "role": "user",
                        "content": [
                            {
                                "type": "tool_result",
                                "tool_use_id": tool_id,
                                "content": json.dumps(tool_result, indent=2)
                            }
                        ]
                    })
            
            # Get Claude's response to tool results
            response = self.create_message(messages, tools)
        
        return tool_results, response


class ReservationAgent:
    """Main agent class coordinating the reservation system interaction."""
    
    def __init__(self):
        try:
            api_key = get_api_key()
            self.api_client = ClaudeAPIClient(api_key)
            self.tools = ToolRegistry.TOOLS
        except ValueError as e:
            self.api_client = None
            self.tools = []
            self.error_message = str(e)
    
    def process_message(self, user_message: str, conversation_history: Optional[List[Dict]] = None) -> Dict[str, Any]:
        if not self.api_client:
            return {
                "response": format_error_message("api_error", self.error_message),
                "tool_results": [],
                "parsed_info": parse_user_message(user_message),
                "success": False,
                "error": self.error_message
            }
        
        try:
            # Prepare messages
            messages = MessageProcessor.prepare_messages(user_message, conversation_history)
            
            # Initial API call
            response = self.api_client.create_message(messages, self.tools)
            
            # Handle tool calls if any
            tool_results, final_response = self.api_client.handle_tool_calls(response, messages, self.tools)
            
            # Extract response text
            response_text = MessageProcessor.extract_response_text(final_response)
            
            return {
                "response": response_text,
                "tool_results": tool_results,
                "parsed_info": parse_user_message(user_message),
                "success": True
            }
            
        except Exception as e:
            error_message = format_error_message("api_error", f"API call failed: {str(e)}")
            return {
                "response": error_message,
                "tool_results": [],
                "parsed_info": parse_user_message(user_message),
                "success": False,
                "error": str(e)
            }
    
    def get_help_message(self) -> str:
        return create_help_message()
    
    def get_welcome_message(self) -> str:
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


# Global agent instance
agent = ReservationAgent()