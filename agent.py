import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from enum import Enum
import json
from pymongo import MongoClient
from langchain.agents import AgentExecutor, create_react_agent
from langchain.tools import Tool
from langchain_community.llms import Ollama
from langchain_ollama import ChatOllama
from langchain.prompts import PromptTemplate
from langchain.schema import AgentAction, AgentFinish
from langchain.memory import ConversationBufferMemory
from pydantic import BaseModel, Field
import random
import requests
from typing import Type
import traceback
import logging

logging.basicConfig(level=logging.INFO)

_global_db_manager = None

@dataclass
class EventPreferences:
    event_type: str
    guest_count: int
    food_preference: str  
    venue_type: str  
    event_date: str
    location: str
    budget: float

@dataclass
class Vendor:
    id: int
    name: str
    category: str
    rating: float
    price_range: str
    location: str
    event_types: List[str]
    food_types: List[str]
    venue_types: List[str]
    featured: bool
    contact_info: str
    description: str
    min_price: float
    max_price: float

class VendorStatus(Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    DECLINED = "declined"

class DatabaseManager:
    def __init__(self, db_uri="MONGO_DB_URI", db_name="event_planner"):
        self.db_uri = db_uri
        self.db_name = db_name
        try:
            self.client = MongoClient(self.db_uri, serverSelectionTimeoutMS=5000)
            self.client.server_info()
            self.db = self.client[self.db_name]
            self.init_database()
            print("✅ MongoDB connected successfully")
        except Exception as e:
            print(f"❌ MongoDB connection failed: {e}")
            print("🔧 Using fallback in-memory storage")
            self.use_fallback = True
            self.fallback_vendors = []
            self.init_fallback_data()
   
    def init_fallback_data(self):
        """Initialize sample vendor data"""
        self.fallback_vendors = [
            {
                "id": 1, "name": "Delicious Delights", "category": "catering", "rating": 4.5,
                "price_range": "mid", "location": "New York",
                "event_types": ["wedding", "birthday", "corporate"],
                "food_types": ["veg", "non_veg"],
                "venue_types": ["indoor", "outdoor"],
                "featured": True, "contact_info": "contact@deliciousdelights.com",
                "description": "Premium catering service with organic ingredients",
                "min_price": 50.0, "max_price": 150.0
            },
            {
                "id": 2, "name": "Grand Ballroom", "category": "venue", "rating": 4.8,
                "price_range": "premium", "location": "New York",
                "event_types": ["wedding", "corporate", "anniversary"],
                "food_types": ["veg", "non_veg"],
                "venue_types": ["indoor"],
                "featured": True, "contact_info": "bookings@grandballroom.com",
                "description": "Elegant ballroom for sophisticated events",
                "min_price": 2000.0, "max_price": 5000.0
            },
            {
                "id": 3, "name": "Garden Paradise", "category": "venue", "rating": 4.6,
                "price_range": "mid", "location": "New York",
                "event_types": ["wedding", "birthday", "anniversary"],
                "food_types": ["veg", "non_veg"],
                "venue_types": ["outdoor"],
                "featured": True, "contact_info": "info@gardenparadise.com",
                "description": "Beautiful outdoor garden venue with natural scenery",
                "min_price": 1500.0, "max_price": 3500.0
            },
            {
                "id": 6, "name": "Capture Moments", "category": "photography", "rating": 4.7,
                "price_range": "premium", "location": "New York",
                "event_types": ["wedding", "birthday", "anniversary"],
                "food_types": ["veg", "non_veg"],
                "venue_types": ["indoor", "outdoor"],
                "featured": True, "contact_info": "hello@capturemoments.com",
                "description": "Professional wedding and event photography",
                "min_price": 800.0, "max_price": 2000.0
            },
            {
                "id": 11, "name": "Dream Decorations", "category": "decoration", "rating": 4.6,
                "price_range": "premium", "location": "New York",
                "event_types": ["wedding", "birthday", "anniversary"],
                "food_types": ["veg", "non_veg"],
                "venue_types": ["indoor", "outdoor"],
                "featured": True, "contact_info": "design@dreamdecorations.com",
                "description": "Luxury event decoration and design",
                "min_price": 1000.0, "max_price": 5000.0
            },
            {
                "id": 16, "name": "Party Vibes DJ", "category": "entertainment", "rating": 4.5,
                "price_range": "mid", "location": "New York",
                "event_types": ["wedding", "birthday", "corporate"],
                "food_types": ["veg", "non_veg"],
                "venue_types": ["indoor", "outdoor"],
                "featured": True, "contact_info": "dj@partyvibes.com",
                "description": "Professional DJ services for all events",
                "min_price": 400.0, "max_price": 1000.0
            }
        ]
   
    def init_database(self):
        if hasattr(self, 'use_fallback'):
            return
           
        try:
            self.db.vendors.create_index([("location", 1)])
            self.db.vendors.create_index([("event_types", 1)])
            self.db.vendors.create_index([("food_types", 1)])
            self.db.vendors.create_index([("venue_types", 1)])
            self.db.vendors.create_index([("featured", -1), ("rating", -1)])
            self.db.vendor_responses.create_index([("vendor_id", 1), ("event_id", 1)])
            self.insert_sample_vendors()
        except Exception as e:
            print(f"Database initialization error: {e}")
   
    def insert_sample_vendors(self):
        if hasattr(self, 'use_fallback'):
            return
           
        try:
            if self.db.vendors.count_documents({}) == 0:
                self.db.vendors.insert_many(self.fallback_vendors)
        except Exception as e:
            print(f"Error inserting sample vendors: {e}")
   
    def get_vendors_by_criteria(self, preferences: EventPreferences) -> List[Vendor]:
        budget_per_category = preferences.budget / 4
       
        if hasattr(self, 'use_fallback'):
            vendor_list = []
            for row in self.fallback_vendors:
                if (row["location"] == preferences.location and
                    preferences.event_type in row["event_types"] and
                    preferences.food_preference in row["food_types"] and
                    preferences.venue_type in row["venue_types"] and
                    row["min_price"] <= budget_per_category):
                   
                    vendor = Vendor(
                        id=row["id"], name=row["name"], category=row["category"],
                        rating=row["rating"], price_range=row["price_range"],
                        location=row["location"], event_types=row["event_types"],
                        food_types=row["food_types"], venue_types=row["venue_types"],
                        featured=row["featured"], contact_info=row["contact_info"],
                        description=row["description"], min_price=row["min_price"],
                        max_price=row["max_price"]
                    )
                    vendor_list.append(vendor)
            return vendor_list
       
        try:
            query = {
                "location": preferences.location,
                "event_types": {"$in": [preferences.event_type]},
                "food_types": {"$in": [preferences.food_preference]},
                "venue_types": {"$in": [preferences.venue_type]},
                "min_price": {"$lte": budget_per_category}
            }
           
            vendors = self.db.vendors.find(query).sort([("featured", -1), ("rating", -1)])
           
            vendor_list = []
            for row in vendors:
                vendor = Vendor(
                    id=row["id"], name=row["name"], category=row["category"],
                    rating=row["rating"], price_range=row["price_range"],
                    location=row["location"], event_types=row["event_types"],
                    food_types=row["food_types"], venue_types=row["venue_types"],
                    featured=row["featured"], contact_info=row["contact_info"],
                    description=row["description"], min_price=row["min_price"],
                    max_price=row["max_price"]
                )
                vendor_list.append(vendor)
           
            return vendor_list
        except Exception as e:
            print(f"Error querying vendors: {e}")
            return []

class VendorTools:
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
    
    def search_vendors(self, preferences_json: str) -> str:
        """Search for vendors based on event preferences"""
        try:
            preferences_dict = json.loads(preferences_json)
            preferences = EventPreferences(**preferences_dict)
            
            print(f"Searching vendors for {preferences.event_type} event in {preferences.location}")
            
            vendors = self.db_manager.get_vendors_by_criteria(preferences)
            print(f"Found {len(vendors)} vendors")
           
            categorized_vendors = {}
            for vendor in vendors:
                if vendor.category not in categorized_vendors:
                    categorized_vendors[vendor.category] = []
                categorized_vendors[vendor.category].append(vendor)
           
            result = {}
            for category, vendor_list in categorized_vendors.items():
                vendor_list.sort(key=lambda x: (x.featured, x.rating), reverse=True)
               
                featured_vendors = [v for v in vendor_list if v.featured]
                non_featured_vendors = [v for v in vendor_list if not v.featured]
               
                selected_vendors = []
                selected_vendors.extend(featured_vendors[:max(2, len(featured_vendors))])
                remaining_slots = min(10, max(5, len(vendor_list))) - len(selected_vendors)
                selected_vendors.extend(non_featured_vendors[:remaining_slots])
               
                result[category] = [asdict(v) for v in selected_vendors[:10]]
           
            return json.dumps(result, indent=2)
           
        except Exception as e:
            error_msg = f"Error searching vendors: {str(e)}\nTraceback: {traceback.format_exc()}"
            print(error_msg)
            return error_msg
    
    def notify_vendors(self, notification_data: str) -> str:
        """Send notification to selected vendors"""
        try:
            data = json.loads(notification_data)
            vendor_ids = data.get('vendor_ids', [])
            event_id = data.get('event_id', 'EVENT_001')
            event_details = data.get('event_details', {})
                
            notifications_sent = []
            for vendor_id in vendor_ids:
                notification_msg = f"New event booking request for Event ID: {event_id}"
                notifications_sent.append({
                    'vendor_id': vendor_id,
                    'status': 'notification_sent',
                    'message': notification_msg
                })
           
            return json.dumps({
                'success': True,
                'notifications_sent': notifications_sent,
                'message': f"Notifications sent to {len(vendor_ids)} vendors"
            })
           
        except Exception as e:
            return f"Error sending notifications: {str(e)}"
    
    def record_vendor_response(self, response_data: str) -> str:
        """Handle vendor responses to event requests"""
        try:
            data = json.loads(response_data)
            vendor_id = data.get('vendor_id')
            status = data.get('status')
            event_id = data.get('event_id', 'EVENT_001')
            
            if not hasattr(self.db_manager, 'use_fallback'):
                self.db_manager.db.vendor_responses.update_one(
                    {"vendor_id": vendor_id, "event_id": event_id},
                    {
                        "$set": {
                            "status": status,
                            "response_date": datetime.now()
                        }
                    },
                    upsert=True
                )
           
            return json.dumps({
                'success': True,
                'vendor_id': vendor_id,
                'event_id': event_id,
                'status': status,
                'message': f"Vendor response recorded: {status}"
            })
           
        except Exception as e:
            return f"Error recording vendor response: {str(e)}"

class EventPlannerAgent:
    def __init__(self, model_name="llama3.1:8b"):
        self.db_manager = DatabaseManager()
        self.vendor_tools = VendorTools(self.db_manager)
        self.llm = self._initialize_llm(model_name)
        self.tools = self._create_tools()
        self.memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)
        
    def _initialize_llm(self, model_name: str):
        try:
            print("Trying ChatOllama...")
            llm = ChatOllama(
                model=model_name,
                base_url="http://localhost:11434",
                temperature=0.1,
                timeout=120,  
                num_predict=2000,  
                top_k=10,
                top_p=0.3,
                repeat_penalty=1.1
            )
            print("✅ ChatOllama connection successful")
            return llm
                   
        except Exception as e:
            print(f"❌ LLM initialization failed: {e}")
            raise Exception(f"LLM initialization failed: {e}")
    
    def _create_tools(self):
        return [
            Tool(
                name="search_vendors",
                description="Search for vendors based on event preferences. Input should be a JSON string with keys: event_type, guest_count, food_preference, venue_type, event_date, location, budget",
                func=self.vendor_tools.search_vendors
            ),
            Tool(
                name="notify_vendors",
                description="Send notifications to selected vendors. Input should be a JSON string with keys: vendor_ids (list), event_id, event_details (dict)",
                func=self.vendor_tools.notify_vendors
            ),
            Tool(
                name="record_vendor_response",
                description="Record vendor responses. Input should be a JSON string with keys: vendor_id, status, event_id",
                func=self.vendor_tools.record_vendor_response
            )
        ]
    
    def _create_prompt_template(self):
        template = """You are Festiva Moments AI Event Planner, an expert event planning assistant. Your goal is to help plan the perfect event by finding suitable vendors within budget.

You have access to the following tools:
{tools}

Use the following format:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

When searching for vendors, always use this JSON format for the search_vendors tool:
{{"event_type": "wedding", "guest_count": 100, "food_preference": "veg", "venue_type": "outdoor", "event_date": "2024-12-15", "location": "New York", "budget": 10000.0}}

For event planning:
1. First search for vendors using the event preferences
2. Analyze the results and categorize vendors by type (catering, venue, photography, decoration, entertainment)
3. Select the best vendors from each category considering rating, price, and features
4. Calculate total estimated costs
5. Provide a comprehensive event planning summary

Be detailed in your vendor analysis and provide clear recommendations.

Previous conversation:
{chat_history}

Question: {input}
{agent_scratchpad}"""

        return PromptTemplate(
            template=template,
            input_variables=["input", "chat_history", "agent_scratchpad"],
            partial_variables={
                "tools": "\n".join([f"{tool.name}: {tool.description}" for tool in self.tools]),
                "tool_names": ", ".join([tool.name for tool in self.tools])
            }
        )
    
    def plan_event(self, preferences: EventPreferences):
        try:
            print("🤖 AI Event Planner Agent is working...")
            
            prompt = self._create_prompt_template()
            agent = create_react_agent(self.llm, self.tools, prompt)
            
            agent_executor = AgentExecutor(
                agent=agent,
                tools=self.tools,
                memory=self.memory,
                verbose=True,
                max_iterations=10,
                handle_parsing_errors=True
            )
            
            planning_request = f"""
            Plan a comprehensive event with the following preferences:
            - Event Type: {preferences.event_type}
            - Guest Count: {preferences.guest_count}
            - Food Preference: {preferences.food_preference}
            - Venue Type: {preferences.venue_type}
            - Event Date: {preferences.event_date}
            - Location: {preferences.location}
            - Budget: ${preferences.budget}
            
            Please search for suitable vendors, analyze options, and provide a detailed event planning summary with:
            1. Recommended vendors for each category
            2. Estimated costs breakdown
            3. Total estimated cost
            4. Next steps for booking
            """
            
            result = agent_executor.invoke({"input": planning_request})
            return result["output"]
            
        except Exception as e:
            error_msg = f"Error in event planning: {str(e)}\nTraceback: {traceback.format_exc()}"
            print(error_msg)
            return error_msg

class EventPlannerApp:
    def __init__(self, model_name="llama3.1:8b"):
        try:
            self.agent = EventPlannerAgent(model_name)
        except Exception as e:
            print(f"Failed to initialize EventPlannerAgent: {e}")
            raise
   
    def get_user_preferences(self):
        return EventPreferences(
            event_type="wedding",
            guest_count=100,
            food_preference="veg",
            venue_type="outdoor",
            event_date="2024-12-15",
            location="New York",
            budget=10000.0
        )
   
    def run_event_planning(self):
       
        preferences = self.get_user_preferences()
        print(f"Planning event with the following preferences:")
        print(f"- Event Type: {preferences.event_type}")
        print(f"- Guest Count: {preferences.guest_count}")
        print(f"- Food Preference: {preferences.food_preference}")
        print(f"- Venue Type: {preferences.venue_type}")
        print(f"- Event Date: {preferences.event_date}")
        print(f"- Location: {preferences.location}")
        print(f"- Budget: ${preferences.budget}")
        print("\n" + "=" * 60)
       
        try:
            print("AI Agent is working on your event planning...")
            print("This may take a few minutes as the local LLM processes your request...")
           
            result = self.agent.plan_event(preferences)
           
            print("\nEvent Planning Results:")
            print("=" * 60)
            print(result)
           
        except Exception as e:
            print(f"Error in event planning: {str(e)}")
            print("Please check if Ollama is running and the model is available.")
            return None

def setup_instructions():
    print("🔧 Setup Instructions for Local LLM:")
    print("=" * 50)
    print("1. Install Ollama: https://ollama.ai/")
    print("2. Run: ollama pull llama3.1:8b")
    print("3. Start Ollama: ollama serve")
    print("4. Install required packages:")
    print("   pip install langchain langchain-community langchain-ollama pymongo")
    print("5. Make sure MongoDB is running locally (optional - fallback mode available)")
    print("=" * 50)

def check_ollama_connection():
    print("🔍 Checking Ollama connection...")
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get('models', [])
            print(f"✅ Ollama is running! Available models: {[m['name'] for m in models]}")
            return True
        else:
            print(f"❌ Ollama responded with status code: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to Ollama. Make sure it's running on http://localhost:11434")
        return False
    except Exception as e:
        print(f"❌ Error connecting to Ollama: {e}")
        return False

if __name__ == "__main__":
    setup_instructions()
   
    if not check_ollama_connection():
        print("Please start Ollama and try again.")
        exit(1)
   
    model_name = "llama3.1:8b"
   
    try:
        app = EventPlannerApp(model_name)
        app.run_event_planning()
    except Exception as e:
        print(f"Application failed to start: {traceback.format_exc()}")