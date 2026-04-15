from sqlalchemy import Column, Integer, String, Float, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from backend.db.database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    reviews = relationship("Review", back_populates="user")

class Destination(Base):
    __tablename__ = "destinations"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    country = Column(String, index=True)
    description = Column(Text)
    safety_score = Column(Float)
    
    hotels = relationship("Hotel", back_populates="destination")
    activities = relationship("Activity", back_populates="destination")

class Hotel(Base):
    __tablename__ = "hotels"
    id = Column(Integer, primary_key=True, index=True)
    destination_id = Column(Integer, ForeignKey("destinations.id"))
    name = Column(String, index=True)
    price_per_night = Column(Float)
    rating = Column(Float)
    
    destination = relationship("Destination", back_populates="hotels")

class Activity(Base):
    __tablename__ = "activities"
    id = Column(Integer, primary_key=True, index=True)
    destination_id = Column(Integer, ForeignKey("destinations.id"))
    name = Column(String)
    description = Column(Text)
    cost = Column(Float)
    
    destination = relationship("Destination", back_populates="activities")

class Review(Base):
    __tablename__ = "reviews"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    destination_id = Column(Integer, ForeignKey("destinations.id"))
    content = Column(Text)
    rating = Column(Integer)
    
    user = relationship("User", back_populates="reviews")
# Add this class to backend/db/models.py

class Flight(Base):
    __tablename__ = "flights"
    id = Column(Integer, primary_key=True, index=True)
    
    # Core flight details (matching what Sky Scrapper API returns)
    airline = Column(String, index=True)
    flight_number = Column(String)
    
    # Locations
    origin = Column(String, index=True)
    destination_id = Column(Integer, ForeignKey("destinations.id"), nullable=True)
    destination_city = Column(String) # Storing string in case it's not in destinations table yet
    
    # Timing
    departure_time = Column(DateTime(timezone=True))
    arrival_time = Column(DateTime(timezone=True))
    
    # Pricing
    price = Column(Float)
    
    # Relationships
    destination = relationship("Destination", foreign_keys=[destination_id])

class RegulatoryRule(Base):
    __tablename__ = "regulatory_rules"
    id = Column(Integer, primary_key=True, index=True)
    country = Column(String, index=True)
    visa_policy = Column(Text)        # Long text about visa rules
    entry_requirements = Column(Text) # Documents, passport validity, etc.
    last_updated = Column(DateTime(timezone=True), server_default=func.now())