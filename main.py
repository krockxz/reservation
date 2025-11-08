"""
Streamlit frontend with clean architecture and improved modularity.
"""

import streamlit as st
from datetime import datetime
from typing import List, Dict, Any

from agent import agent
from utils import create_help_message


class SessionManager:
    """Manages Streamlit session state."""
    
    @staticmethod
    def initialize():
        if "messages" not in st.session_state:
            st.session_state.messages = []
        if "show_help" not in st.session_state:
            st.session_state.show_help = False
        if "conversation_count" not in st.session_state:
            st.session_state.conversation_count = 0
    
    @staticmethod
    def add_message(role: str, content: str, tool_results: List[Dict] = None):
        message = {
            "role": role, 
            "content": content,
            "tool_results": tool_results or []
        }
        st.session_state.messages.append(message)
        st.session_state.conversation_count += 1
    
    @staticmethod
    def clear():
        st.session_state.messages = []
        st.session_state.conversation_count = 0
    
    @staticmethod
    def toggle_help():
        st.session_state.show_help = not st.session_state.show_help


class MessageRenderer:
    """Handles rendering of chat messages and UI components."""
    
    @staticmethod
    def render_message(role: str, content: str, tool_results: List[Dict] = None):
        with st.chat_message(role):
            if role == "assistant":
                st.markdown(content, unsafe_allow_html=True)
                MessageRenderer._render_tool_results(tool_results)
            else:
                st.write(content)
    
    @staticmethod
    def _render_tool_results(tool_results: List[Dict]):
        if not tool_results:
            return
        
        with st.expander("View Actions Taken", expanded=False):
            for i, tool_result in enumerate(tool_results, 1):
                st.write(f"**{i}. {tool_result['tool_name'].replace('_', ' ').title()}**")
                if tool_result['result'].get('error'):
                    st.error(f"Error: {tool_result['result']['error']}")
                else:
                    st.success(f"Success: {tool_result['tool_name']} executed")
                    with st.expander("Details", expanded=False):
                        st.json(tool_result['result'])
    
    @staticmethod
    def render_welcome():
        st.success(agent.get_welcome_message())
    
    @staticmethod
    def render_conversation():
        for message in st.session_state.messages:
            MessageRenderer.render_message(
                message["role"], 
                message["content"],
                message.get("tool_results")
            )
    
    @staticmethod
    def render_help():
        help_tabs = st.tabs(["Commands", "Examples", "Tips"])
        
        with help_tabs[0]:
            st.markdown(create_help_message(), unsafe_allow_html=True)
        
        with help_tabs[1]:
            st.markdown("""
            ### Example Conversations:
            
            **Restaurant Search:**
            ```
            User: "I want Italian food for 4 people in Indiranagar"
            Bot: Shows list of Italian restaurants with capacity and ratings
            ```
            
            **Availability Check:**
            ```
            User: "Is Bella Vista available tomorrow at 7 PM for 2 people?"
            Bot: Checks availability and suggests alternatives if needed
            ```
            
            **Make Reservation:**
            ```
            User: "Book table for 2 at Spice Garden tomorrow 8 PM, email: john@email.com"
            Bot: Creates reservation and sends confirmation
            ```
            """)
        
        with help_tabs[2]:
            st.markdown("""
            ### Pro Tips:
            
            - Be specific with party size, date, time for faster service
            - Mention location to help find nearby restaurants
            - Set budget preferences for better recommendations
            - Provide email for booking confirmations
            - Save booking ID for changes and cancellations
            - Book in advance for popular restaurants
            
            ### Search Filters:
            - Cuisines: Italian, Indian, Chinese, American, Fusion
            - Locations: Indiranagar, Koramangala, Whitefield, MG Road, HSR Layout, Jayanagar, BTM Layout, Electronic City, Marathahalli, Banashankari, Ub City
            - Party Size: Any number from 1 to 20+
            - Price Range: 1 (Budget) to 5 (Luxury)
            """)


class QuickActions:
    """Handles quick action buttons and sample queries."""
    
    SAMPLE_QUERIES = {
        "cuisine": [
            "Show me Italian restaurants in Indiranagar",
            "Find Indian cuisine for 4 people",
            "Chinese restaurants near Whitefield",
            "American food for couples",
            "Fusion restaurants with good ratings"
        ],
        "availability": [
            "Check availability at Bella Vista for tomorrow 7 PM",
            "Is Spice Garden available for 2 people this Friday?",
            "Table for 4 at Dragon Palace tonight",
            "Availability at The American Diner for Saturday evening"
        ]
    }
    
    @staticmethod
    def render():
        st.subheader("Quick Actions")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("Find Restaurants", use_container_width=True):
                SessionManager.add_message(
                    "assistant", 
                    agent.get_welcome_message(),
                    []
                )
                st.rerun()
        
        with col2:
            if st.button("Search by Cuisine", use_container_width=True):
                selected_query = st.selectbox(
                    "Choose a sample query:", 
                    QuickActions.SAMPLE_QUERIES["cuisine"], 
                    key="cuisine_search"
                )
                if st.button("Search", key="search_cuisine"):
                    MessageHandler.process_user_input(selected_query)
        
        with col3:
            if st.button("Check Availability", use_container_width=True):
                selected_query = st.selectbox(
                    "Choose a sample query:", 
                    QuickActions.SAMPLE_QUERIES["availability"], 
                    key="availability_search"
                )
                if st.button("Check", key="check_availability"):
                    MessageHandler.process_user_input(selected_query)


class SidebarComponents:
    """Renders sidebar components."""
    
    @staticmethod
    def render_stats():
        if st.session_state.conversation_count > 0:
            st.sidebar.markdown("### Session Stats")
            st.sidebar.markdown(f"**Messages:** {st.session_state.conversation_count}")
            st.sidebar.markdown("**Restaurant Database:** 50 restaurants")
            st.sidebar.markdown("**Available Cuisines:** 5 types")
            st.sidebar.markdown("**Locations Covered:** 11 areas")
    
    @staticmethod
    def render_featured_restaurants():
        st.sidebar.markdown("### Featured Restaurants")
        
        featured = [
            {"name": "Bella Vista Italian", "cuisine": "Italian", "rating": 4.5, "location": "Indiranagar"},
            {"name": "Spice Garden", "cuisine": "Indian", "rating": 4.2, "location": "Koramangala"},
            {"name": "Dragon Palace", "cuisine": "Chinese", "rating": 4.0, "location": "Whitefield"},
            {"name": "The American Diner", "cuisine": "American", "rating": 4.3, "location": "MG Road"},
            {"name": "Fusion Hub", "cuisine": "Fusion", "rating": 4.4, "location": "HSR Layout"}
        ]
        
        for restaurant in featured:
            st.sidebar.markdown(f"""
            **{restaurant['name']}**  
            {restaurant['cuisine']} • {restaurant['rating']}  
            {restaurant['location']}
            """)
    
    @staticmethod
    def render_controls():
        if st.button("Show Help", use_container_width=True):
            SessionManager.toggle_help()
        
        if st.button("Clear Chat", use_container_width=True):
            SessionManager.clear()
            st.rerun()


class MessageHandler:
    """Handles message processing and user input."""
    
    @staticmethod
    def process_user_input(user_input: str):
        if not user_input.strip():
            return
        
        # Add user message
        SessionManager.add_message("user", user_input)
        MessageRenderer.render_message("user", user_input)
        
        # Get conversation history (last 10 messages)
        conversation_history = st.session_state.messages[-10:]
        
        # Process with agent
        with st.spinner("Thinking..."):
            response_data = agent.process_message(user_input, conversation_history[:-1])
        
        # Add and display assistant response
        SessionManager.add_message(
            "assistant",
            response_data["response"],
            response_data.get("tool_results", [])
        )
        
        MessageRenderer.render_message(
            "assistant",
            response_data["response"],
            response_data.get("tool_results", [])
        )


class App:
    """Main application class."""
    
    @staticmethod
    def setup_page_config():
        st.set_page_config(
            page_title="GoodFoods Reservation System",
            page_icon="restaurant",
            layout="wide",
            initial_sidebar_state="expanded"
        )
    
    @staticmethod
    def apply_custom_styles():
        st.markdown("""
        <style>
        .stChatMessage {
            border-radius: 10px;
            padding: 10px;
            margin-bottom: 10px;
        }
        .stTextInput > div > div > input {
            border-radius: 20px;
            padding: 10px 15px;
        }
        .stButton > button {
            border-radius: 20px;
            padding: 8px 16px;
        }
        </style>
        """, unsafe_allow_html=True)
    
    @staticmethod
    def render_header():
        st.title("GoodFoods Restaurant Reservation System")
        st.markdown("*Your AI-powered dining assistant for Bangalore's best restaurants*")
    
    @staticmethod
    def render_footer():
        st.markdown("---")
        st.markdown("""
        <div style='text-align: center; color: #666;'>
        Ask me about restaurants, availability, bookings, or discounts  
        Powered by Claude AI | GoodFoods Bangalore
        </div>
        """, unsafe_allow_html=True)
    
    @staticmethod
    def render_layout():
        col_main, col_sidebar = st.columns([3, 1])
        
        with col_sidebar:
            SidebarComponents.render_stats()
            SidebarComponents.render_featured_restaurants()
            SidebarComponents.render_controls()
        
        with col_main:
            if st.session_state.show_help:
                MessageRenderer.render_help()
                st.divider()
            
            if not st.session_state.messages:
                MessageRenderer.render_welcome()
                QuickActions.render()
            else:
                MessageRenderer.render_conversation()
            
            # Chat input
            if prompt := st.chat_input("Type your message here... (e.g., 'Find Italian restaurants for 4 people')"):
                MessageHandler.process_user_input(prompt)
    
    @staticmethod
    def run():
        # Initialize session state
        SessionManager.initialize()
        
        # Setup page
        App.setup_page_config()
        App.apply_custom_styles()
        
        # Render components
        App.render_header()
        App.render_layout()
        App.render_footer()


if __name__ == "__main__":
    App.run()