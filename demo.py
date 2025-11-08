"""
Demo script to showcase the reservation system functionality.
"""

import json
from datetime import datetime, timedelta
from tools import (
    search_restaurants, get_restaurant_details, check_availability,
    create_reservation, cancel_reservation, apply_discount
)
from utils import format_restaurant_for_display, format_reservation_confirmation


class RestaurantDemo:
    """Demonstrates restaurant search functionality."""
    
    @staticmethod
    def show_search_results():
        print("\n" + "="*60)
        print("RESTAURANT SEARCH DEMO")
        print("="*60)
        
        # Search Italian restaurants
        print("\n1. Searching for Italian restaurants...")
        results = search_restaurants(cuisine="Italian", party_size=4)
        
        print(f"Found {results['total_found']} Italian restaurants:")
        for i, restaurant in enumerate(results["restaurants"][:3], 1):
            print(f"\n{i}. {restaurant['name']} (ID: {restaurant['id']})")
            print(f"   Location: {restaurant['location']} | Rating: {restaurant['current_rating']}/5 | Price: {'$' * restaurant['price_range']}")
            print(f"   Capacity: {restaurant['capacity']} | Cuisine: {restaurant['cuisine']}")
        
        # Search budget options
        print("\n2. Searching for budget-friendly restaurants...")
        results = search_restaurants(price_range=2, party_size=2)
        
        print(f"Found {results['total_found']} budget-friendly restaurants:")
        for i, restaurant in enumerate(results["restaurants"][:2], 1):
            print(f"\n{i}. {restaurant['name']} (ID: {restaurant['id']})")
            print(f"   Location: {restaurant['location']} | Rating: {restaurant['current_rating']}/5")
        
        return results["restaurants"][0]["id"]


class DetailsDemo:
    """Demonstrates restaurant details functionality."""
    
    @staticmethod
    def show_details(restaurant_id):
        print("\n" + "="*60)
        print("RESTAURANT DETAILS DEMO")
        print("="*60)
        
        result = get_restaurant_details(restaurant_id)
        if result["restaurant"]:
            print(f"\nDetailed Information:")
            print(format_restaurant_for_display(result["restaurant"]))
        
        return restaurant_id


class AvailabilityDemo:
    """Demonstrates availability checking."""
    
    @staticmethod
    def show_availability(restaurant_id):
        print("\n" + "="*60)
        print("AVAILABILITY CHECK DEMO")
        print("="*60)
        
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        test_times = ["19:00", "20:00", "21:00"]
        
        for time in test_times:
            print(f"\nChecking availability for {tomorrow} at {time}...")
            availability = check_availability(
                restaurant_id=restaurant_id,
                date=tomorrow,
                time=time,
                party_size=4
            )
            
            if availability["available"]:
                print(f"Available! Restaurant: {availability['restaurant_name']}")
                print(f"   Current guests: {availability['total_guests_booked']}/{availability['max_capacity_at_time']}")
            else:
                print(f"Not available")
                if availability.get("alternative_times"):
                    print(f"   Alternative times: {', '.join(availability['alternative_times'])}")
        
        return tomorrow, "19:00"


class BookingDemo:
    """Demonstrates reservation creation."""
    
    @staticmethod
    def create_booking(restaurant_id, date, time):
        print("\n" + "="*60)
        print("RESERVATION BOOKING DEMO")
        print("="*60)
        
        result = create_reservation(
            restaurant_id=restaurant_id,
            date=date,
            time=time,
            party_size=4,
            user_email="demo@goodfoods.com",
            special_requests="Window seat preferred, anniversary celebration"
        )
        
        if result["success"]:
            reservation = result["reservation"]
            print(f"\n{result['message']}")
            print(format_reservation_confirmation(reservation))
            return reservation["id"]
        else:
            print(f"Booking failed: {result.get('error', 'Unknown error')}")
            return None


class DiscountDemo:
    """Demonstrates discount application."""
    
    @staticmethod
    def apply_discounts(reservation_id):
        print("\n" + "="*60)
        print("DISCOUNT APPLICATION DEMO")
        print("="*60)
        
        if not reservation_id:
            print("No reservation ID available for discount demo")
            return
        
        discount_codes = ["WELCOME10", "FIRST15", "HAPPY20", "LOYALTY25", "SPECIAL30"]
        
        for code in discount_codes[:2]:  # Test first two codes
            print(f"\nApplying discount code: {code}")
            result = apply_discount(reservation_id, code)
            
            if result["discount_applied"]:
                print(f"{result['message']}")
                print(f"   You save {result['discount_percentage']}%!")
            else:
                print(f"Failed: {result.get('error', 'Unknown error')}")


class CancellationDemo:
    """Demonstrates reservation cancellation."""
    
    @staticmethod
    def cancel_booking(reservation_id):
        print("\n" + "="*60)
        print("RESERVATION CANCELLATION DEMO")
        print("="*60)
        
        if not reservation_id:
            print("No reservation ID available for cancellation demo")
            return
        
        print(f"\nCancelling reservation #{reservation_id}...")
        result = cancel_reservation(reservation_id)
        
        if result["cancelled"]:
            print(f"{result['message']}")
            print(f"   Restaurant: {result['restaurant_name']}")
            print(f"   Date & Time: {result['date']} at {result['time']}")
        else:
            print(f"Cancellation failed: {result.get('error', 'Unknown error')}")


class DatabaseDemo:
    """Shows database statistics."""
    
    @staticmethod
    def show_statistics():
        print("\n" + "="*60)
        print("DATABASE STATISTICS")
        print("="*60)
        
        try:
            with open("data/restaurants.json", "r") as f:
                data = json.load(f)
                restaurants = data["restaurants"]
            
            # Calculate statistics
            cuisines = {}
            locations = {}
            total_capacity = 0
            
            for restaurant in restaurants:
                # Count cuisines
                cuisine = restaurant["cuisine"]
                cuisines[cuisine] = cuisines.get(cuisine, 0) + 1
                
                # Count locations
                location = restaurant["location"]
                locations[location] = locations.get(location, 0) + 1
                
                # Sum capacity
                total_capacity += restaurant["capacity"]
            
            print(f"\nTotal Restaurants: {len(restaurants)}")
            print(f"Total Capacity: {total_capacity:,} guests")
            print(f"Average Rating: {sum(r['current_rating'] for r in restaurants)/len(restaurants):.1f}/5")
            
            print(f"\nCuisine Distribution:")
            for cuisine, count in sorted(cuisines.items()):
                print(f"   {cuisine}: {count} restaurants")
            
            print(f"\nTop Locations:")
            sorted_locations = sorted(locations.items(), key=lambda x: x[1], reverse=True)
            for location, count in sorted_locations[:5]:
                print(f"   {location}: {count} restaurants")
        
        except Exception as e:
            print(f"Error loading database: {e}")


class DemoRunner:
    """Orchestrates the complete demo flow."""
    
    @staticmethod
    def run():
        print("GOODFOODS RESERVATION SYSTEM - COMPLETE DEMO")
        print("="*60)
        print("This demo showcases all core functionality without requiring Claude API access.")
        
        # Show database statistics
        DatabaseDemo.show_statistics()
        
        # Restaurant search demo
        restaurant_id = RestaurantDemo.show_search_results()
        
        # Restaurant details demo
        restaurant_id = DetailsDemo.show_details(restaurant_id)
        
        # Availability check demo
        date, time = AvailabilityDemo.show_availability(restaurant_id)
        
        # Booking demo
        reservation_id = BookingDemo.create_booking(restaurant_id, date, time)
        
        # Discount demo
        DiscountDemo.apply_discounts(reservation_id)
        
        # Note about cancellation
        print(f"\nNote: Reservation #{reservation_id} preserved for testing")
        print("To test cancellation, modify demo.py to call CancellationDemo.cancel_booking()")
        
        print("\n" + "="*60)
        print("DEMO COMPLETED SUCCESSFULLY!")
        print("="*60)
        print("\nNext Steps:")
        print("1. Set up your Claude API key in .env file")
        print("2. Run 'streamlit run main.py' to start the web interface")
        print("3. Try the interactive chat with the AI agent")
        print("\nExample queries to try:")
        print("- 'Find Italian restaurants for 4 people in Indiranagar'")
        print("- 'Is there availability at Bella Vista tomorrow evening?'")
        print("- 'Book a table for 2 at Spice Garden for Friday 8 PM'")
        print("- 'Apply discount code WELCOME10 to my booking'")


if __name__ == "__main__":
    DemoRunner.run()