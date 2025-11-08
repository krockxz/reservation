"""
Reservation system tools with clean, modular architecture.
"""

import json
from datetime import datetime
from typing import Dict, List, Optional, Any
from pydantic import BaseModel


class Reservation(BaseModel):
    id: int
    restaurant_id: int
    restaurant_name: str
    date: str
    time: str
    party_size: int
    user_email: str
    special_requests: Optional[str] = None
    status: str
    created_at: str


class DataStore:
    """Handles data persistence operations."""
    
    def __init__(self, restaurants_file: str = "data/restaurants.json", 
                 reservations_file: str = "data/reservations.json"):
        self.restaurants_file = restaurants_file
        self.reservations_file = reservations_file
    
    def load_restaurants(self) -> List[Dict]:
        with open(self.restaurants_file, "r") as f:
            data = json.load(f)
            return data["restaurants"]
    
    def load_reservations(self) -> List[Reservation]:
        with open(self.reservations_file, "r") as f:
            data = json.load(f)
            return [Reservation(**res) for res in data.get("reservations", [])]
    
    def get_next_reservation_id(self) -> int:
        with open(self.reservations_file, "r") as f:
            data = json.load(f)
            return data.get("next_reservation_id", 1)
    
    def save_reservations(self, reservations: List[Reservation], next_id: int) -> None:
        data = {
            "reservations": [res.dict() for res in reservations],
            "next_reservation_id": next_id
        }
        with open(self.reservations_file, "w") as f:
            json.dump(data, f, indent=2, default=str)


class RestaurantRepository:
    """Restaurant data access operations."""
    
    def __init__(self, datastore: DataStore):
        self.datastore = datastore
        self._restaurants = None
    
    def _load_if_needed(self):
        if self._restaurants is None:
            self._restaurants = self.datastore.load_restaurants()
    
    def find_by_id(self, restaurant_id: int) -> Optional[Dict]:
        self._load_if_needed()
        for restaurant in self._restaurants:
            if restaurant["id"] == restaurant_id:
                return restaurant
        return None
    
    def search(self, cuisine: Optional[str] = None, party_size: Optional[int] = None,
               location: Optional[str] = None, price_range: Optional[int] = None,
               capacity_min: Optional[int] = None) -> List[Dict]:
        self._load_if_needed()
        
        results = []
        for restaurant in self._restaurants:
            if cuisine and restaurant["cuisine"].lower() != cuisine.lower():
                continue
            if party_size and restaurant["capacity"] < party_size:
                continue
            if location and location.lower() not in restaurant["location"].lower():
                continue
            if price_range and restaurant["price_range"] != price_range:
                continue
            if capacity_min and restaurant["capacity"] < capacity_min:
                continue
            
            results.append(restaurant)
        
        return sorted(results, key=lambda x: x["current_rating"], reverse=True)[:10]


class ReservationRepository:
    """Reservation data access operations."""
    
    def __init__(self, datastore: DataStore):
        self.datastore = datastore
        self._reservations = None
    
    def _load_if_needed(self):
        if self._reservations is None:
            self._reservations = self.datastore.load_reservations()
    
    def add(self, reservation: Reservation) -> None:
        self._load_if_needed()
        self._reservations.append(reservation)
        next_id = self.datastore.get_next_reservation_id()
        self.datastore.save_reservations(self._reservations, next_id)
    
    def find_by_id(self, reservation_id: int) -> Optional[Reservation]:
        self._load_if_needed()
        for reservation in self._reservations:
            if reservation.id == reservation_id:
                return reservation
        return None
    
    def find_confirmed(self, restaurant_id: int, date: str, time: str) -> List[Reservation]:
        self._load_if_needed()
        return [
            res for res in self._reservations
            if (res.restaurant_id == restaurant_id and 
                res.date == date and 
                res.time == time and
                res.status == "confirmed")
        ]
    
    def update(self, reservation: Reservation) -> None:
        self._load_if_needed()
        for i, res in enumerate(self._reservations):
            if res.id == reservation.id:
                self._reservations[i] = reservation
                next_id = self.datastore.get_next_reservation_id()
                self.datastore.save_reservations(self._reservations, next_id)
                break


class DateTimeValidator:
    """Handles date and time validation."""
    
    @staticmethod
    def parse_datetime(date_str: str, time_str: str) -> datetime:
        return datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
    
    @staticmethod
    def is_future_datetime(date_str: str, time_str: str) -> bool:
        try:
            booking_dt = DateTimeValidator.parse_datetime(date_str, time_str)
            return booking_dt >= datetime.now()
        except ValueError:
            return False
    
    @staticmethod
    def is_valid_date(date_str: str) -> bool:
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True
        except ValueError:
            return False
    
    @staticmethod
    def is_valid_time(time_str: str) -> bool:
        try:
            datetime.strptime(time_str, "%H:%M")
            return True
        except ValueError:
            return False


class EmailValidator:
    """Simple email validation."""
    
    @staticmethod
    def is_valid_email(email: str) -> bool:
        import re
        pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
        return bool(re.match(pattern, email))


class ReservationService:
    """Business logic for reservation operations."""
    
    def __init__(self, restaurant_repo: RestaurantRepository, 
                 reservation_repo: ReservationRepository):
        self.restaurant_repo = restaurant_repo
        self.reservation_repo = reservation_repo
    
    def check_capacity(self, restaurant: Dict, party_size: int) -> bool:
        return party_size <= restaurant["capacity"]
    
    def check_availability(self, restaurant_id: int, date: str, time: str, 
                          party_size: int) -> Dict[str, Any]:
        restaurant = self.restaurant_repo.find_by_id(restaurant_id)
        if not restaurant:
            return {"error": f"Restaurant {restaurant_id} not found", "available": False}
        
        if not DateTimeValidator.is_future_datetime(date, time):
            return {"error": "Cannot book for past dates", "available": False}
        
        if not self.check_capacity(restaurant, party_size):
            return {
                "error": f"Restaurant capacity ({restaurant['capacity']}) insufficient for party size {party_size}",
                "available": False
            }
        
        confirmed_reservations = self.reservation_repo.find_confirmed(
            restaurant_id, date, time
        )
        total_guests = sum(res.party_size for res in confirmed_reservations)
        max_capacity = int(restaurant["capacity"] * 0.6)
        
        available = total_guests + party_size <= max_capacity
        alternatives = self._find_alternative_times(restaurant_id, date, time, party_size) if not available else []
        
        return {
            "available": available,
            "restaurant_name": restaurant["name"],
            "requested_time": time,
            "party_size": party_size,
            "total_guests_booked": total_guests,
            "max_capacity_at_time": max_capacity,
            "alternative_times": alternatives[:3],
            "restaurant_capacity": restaurant["capacity"]
        }
    
    def _find_alternative_times(self, restaurant_id: int, date: str, time: str, 
                               party_size: int) -> List[str]:
        alternatives = []
        try:
            base_time = DateTimeValidator.parse_datetime(date, time)
            for hour_offset in range(-2, 3):
                if hour_offset == 0:
                    continue
                alt_time = base_time.replace(hour=(base_time.hour + hour_offset) % 24)
                alt_time_str = alt_time.strftime("%H:%M")
                
                availability = self.check_availability(restaurant_id, date, alt_time_str, party_size)
                if availability.get("available"):
                    alternatives.append(alt_time_str)
        except ValueError:
            pass
        return alternatives
    
    def create_reservation(self, restaurant_id: int, date: str, time: str,
                          party_size: int, user_email: str,
                          special_requests: Optional[str] = None) -> Dict[str, Any]:
        restaurant = self.restaurant_repo.find_by_id(restaurant_id)
        if not restaurant:
            return {"error": f"Restaurant {restaurant_id} not found", "reservation": None}
        
        if not EmailValidator.is_valid_email(user_email):
            return {"error": "Invalid email format", "reservation": None}
        
        availability = self.check_availability(restaurant_id, date, time, party_size)
        if not availability.get("available"):
            return {
                "error": "Requested time slot not available",
                "available_alternatives": availability.get("alternative_times", []),
                "reservation": None
            }
        
        next_id = DataStore().get_next_reservation_id()
        reservation = Reservation(
            id=next_id,
            restaurant_id=restaurant_id,
            restaurant_name=restaurant["name"],
            date=date,
            time=time,
            party_size=party_size,
            user_email=user_email,
            special_requests=special_requests,
            status="confirmed",
            created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
        
        self.reservation_repo.add(reservation)
        return {
            "reservation": reservation.dict(),
            "success": True,
            "message": f"Reservation confirmed! Your booking ID is {reservation.id}"
        }
    
    def cancel_reservation(self, reservation_id: int) -> Dict[str, Any]:
        reservation = self.reservation_repo.find_by_id(reservation_id)
        if not reservation:
            return {"error": f"Reservation {reservation_id} not found", "cancelled": False}
        
        if reservation.status == "cancelled":
            return {"error": "Reservation already cancelled", "cancelled": False}
        
        try:
            if not DateTimeValidator.is_future_datetime(reservation.date, reservation.time):
                return {"error": "Cannot cancel past reservations", "cancelled": False}
        except ValueError:
            pass
        
        reservation.status = "cancelled"
        self.reservation_repo.update(reservation)
        
        return {
            "cancelled": True,
            "reservation_id": reservation_id,
            "restaurant_name": reservation.restaurant_name,
            "date": reservation.date,
            "time": reservation.time,
            "message": f"Reservation {reservation_id} cancelled successfully"
        }


class DiscountService:
    """Handles discount operations."""
    
    DISCOUNT_CODES = {
        "WELCOME10": {"percentage": 10, "description": "Welcome discount - 10% off"},
        "FIRST15": {"percentage": 15, "description": "First time booking - 15% off"},
        "HAPPY20": {"percentage": 20, "description": "Happy hour special - 20% off"},
        "LOYALTY25": {"percentage": 25, "description": "Loyalty reward - 25% off"},
        "SPECIAL30": {"percentage": 30, "description": "Special promotion - 30% off"}
    }
    
    def __init__(self, reservation_repo: ReservationRepository):
        self.reservation_repo = reservation_repo
    
    def apply_discount(self, reservation_id: int, discount_code: str) -> Dict[str, Any]:
        reservation = self.reservation_repo.find_by_id(reservation_id)
        if not reservation:
            return {"error": f"Reservation {reservation_id} not found", "discount_applied": False}
        
        if reservation.status != "confirmed":
            return {"error": "Discount only applies to confirmed reservations", "discount_applied": False}
        
        discount_code = discount_code.upper()
        if discount_code not in self.DISCOUNT_CODES:
            return {
                "error": f"Invalid discount code: {discount_code}",
                "available_codes": list(self.DISCOUNT_CODES.keys()),
                "discount_applied": False
            }
        
        discount_info = self.DISCOUNT_CODES[discount_code]
        return {
            "discount_applied": True,
            "reservation_id": reservation_id,
            "discount_code": discount_code,
            "discount_percentage": discount_info["percentage"],
            "discount_description": discount_info["description"],
            "message": f"Discount code {discount_code} applied - {discount_info['description']}"
        }


# Initialize services with dependency injection
datastore = DataStore()
restaurant_repo = RestaurantRepository(datastore)
reservation_repo = ReservationRepository(datastore)
reservation_service = ReservationService(restaurant_repo, reservation_repo)
discount_service = DiscountService(reservation_repo)


# Public API functions (keeping original interface for compatibility)
def search_restaurants(cuisine: Optional[str] = None, party_size: Optional[int] = None,
                       location: Optional[str] = None, price_range: Optional[int] = None,
                       capacity_min: Optional[int] = None) -> Dict[str, Any]:
    restaurants = restaurant_repo.search(cuisine, party_size, location, price_range, capacity_min)
    return {
        "restaurants": restaurants,
        "total_found": len(restaurants),
        "search_criteria": {
            "cuisine": cuisine,
            "party_size": party_size,
            "location": location,
            "price_range": price_range,
            "capacity_min": capacity_min
        }
    }


def get_restaurant_details(restaurant_id: int) -> Dict[str, Any]:
    restaurant = restaurant_repo.find_by_id(restaurant_id)
    if restaurant:
        return {"restaurant": restaurant, "success": True}
    return {"error": f"Restaurant {restaurant_id} not found", "restaurant": None}


def check_availability(restaurant_id: int, date: str, time: str, 
                      party_size: int) -> Dict[str, Any]:
    return reservation_service.check_availability(restaurant_id, date, time, party_size)


def create_reservation(restaurant_id: int, date: str, time: str, party_size: int,
                      user_email: str, special_requests: Optional[str] = None) -> Dict[str, Any]:
    return reservation_service.create_reservation(
        restaurant_id, date, time, party_size, user_email, special_requests
    )


def cancel_reservation(reservation_id: int) -> Dict[str, Any]:
    return reservation_service.cancel_reservation(reservation_id)


def apply_discount(reservation_id: int, discount_code: str) -> Dict[str, Any]:
    return discount_service.apply_discount(reservation_id, discount_code)