# 🎉 Festiva Moments AI Event Planner

> Transform your event planning dreams into reality with the power of AI! 

**Festiva Moments** is an intelligent event planning assistant that leverages local LLM technology to help you discover, evaluate, and coordinate with the perfect vendors for your special occasions.

## ✨ Features

🤖 **AI-Powered Planning** - Intelligent agent that understands your preferences and finds the best vendors  
🏪 **Smart Vendor Matching** - Advanced filtering by location, budget, event type, and dietary preferences  
💰 **Budget-Aware Recommendations** - Automatically calculates costs and suggests vendors within your budget  
📊 **Comprehensive Analysis** - Detailed breakdowns with ratings, pricing, and vendor comparisons  
🔄 **Real-time Notifications** - Automated vendor communication and response tracking  
💾 **Flexible Storage** - MongoDB integration with intelligent fallback to in-memory storage  

## 🎭 Perfect For

- 💒 **Weddings** - Find caterers, venues, photographers, decorators, and entertainment
- 🎂 **Birthday Parties** - Celebrate with style using curated vendor recommendations  
- 🏢 **Corporate Events** - Professional venues and services for business occasions
- 💕 **Anniversaries** - Romantic settings and specialized service providers
- 🎊 **Custom Celebrations** - Flexible planning for any special occasion

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- [Ollama](https://ollama.ai/) installed and running
- MongoDB (optional - fallback mode available)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd festiva-moments-ai-planner
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Setup Ollama (Local LLM)**
   ```bash
   # Install Ollama from https://ollama.ai/
   ollama pull llama3.1:8b
   ollama serve
   ```

4. **Run the application**
   ```bash
   python event_planner.py
   ```

## 🎯 How It Works

### 1. **Define Your Vision**
Set your event preferences:
- Event type (wedding, birthday, corporate, etc.)
- Guest count and venue preferences  
- Food preferences (vegetarian, non-vegetarian)
- Budget constraints
- Location and date

### 2. **AI Magic Happens**
Our intelligent agent:
- 🔍 Searches through vendor databases
- 📊 Analyzes ratings, pricing, and compatibility
- 🎯 Filters by your specific requirements
- 💡 Provides smart recommendations

### 3. **Get Your Perfect Plan**
Receive detailed recommendations including:
- **Categorized vendor lists** (catering, venue, photography, etc.)
- **Cost breakdowns** with budget analysis
- **Vendor contact information** and descriptions
- **Next steps** for booking coordination

## 🛠️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   User Input    │───▶│  AI Agent Core   │───▶│  Vendor Tools   │
│  (Preferences)  │    │  (LangChain +    │    │  (Search &      │
└─────────────────┘    │   Ollama LLM)    │    │   Notify)       │
                       └──────────────────┘    └─────────────────┘
                                │                        │
                       ┌──────────────────┐    ┌─────────────────┐
                       │   Memory &       │    │   Database      │
                       │   Conversation   │    │  (MongoDB +     │
                       │     History      │    │   Fallback)     │
                       └──────────────────┘    └─────────────────┘
```

## 📋 Configuration

### Environment Variables
Create a `.env` file:
```env
MONGO_DB_URI=mongodb://localhost:27017
OLLAMA_BASE_URL=http://localhost:11434
MODEL_NAME=llama3.1:8b
```

### Customizing Event Preferences
Modify the `get_user_preferences()` method in `EventPlannerApp`:

```python
def get_user_preferences(self):
    return EventPreferences(
        event_type="wedding",        # wedding, birthday, corporate, anniversary
        guest_count=100,             # Number of guests
        food_preference="veg",       # veg, non_veg
        venue_type="outdoor",        # indoor, outdoor
        event_date="2024-12-15",     # YYYY-MM-DD format
        location="New York",         # City name
        budget=10000.0               # Budget in USD
    )
```

## 🎨 Sample Output

```
🤖 AI Event Planner Agent is working...

Event Planning Results:
═══════════════════════════════════════

📍 VENUE RECOMMENDATIONS
• Grand Ballroom - ⭐ 4.8/5 - $2,000-$5,000
  Elegant ballroom for sophisticated events
  📧 bookings@grandballroom.com

• Garden Paradise - ⭐ 4.6/5 - $1,500-$3,500  
  Beautiful outdoor garden venue with natural scenery
  📧 info@gardenparadise.com

🍽️ CATERING OPTIONS
• Delicious Delights - ⭐ 4.5/5 - $50-$150/person
  Premium catering service with organic ingredients
  📧 contact@deliciousdelights.com

💰 ESTIMATED TOTAL: $8,500 (within $10,000 budget)
✅ Budget Status: Under budget by $1,500
```

## 🧪 Features in Detail

### Intelligent Vendor Matching
- **Multi-criteria filtering** by location, event type, dietary needs
- **Rating-based sorting** with featured vendor prioritization
- **Budget-aware suggestions** that respect your financial constraints

### AI Agent Capabilities
- **Natural language processing** for complex event requirements
- **Contextual memory** that remembers conversation history  
- **Tool integration** for database queries and vendor communication
- **Error handling** with graceful fallbacks

### Flexible Data Storage
- **Primary**: MongoDB for scalable vendor data management
- **Fallback**: In-memory storage when database is unavailable
- **Sample data included** for immediate testing

## 🤝 Contributing

We welcome contributions! Here are some ways you can help:

- 🐛 Report bugs and issues
- 💡 Suggest new features or improvements  
- 📖 Improve documentation
- 🧪 Add test coverage
- 🎨 Enhance the user interface

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **LangChain** for the powerful agent framework
- **Ollama** for local LLM capabilities  
- **MongoDB** for flexible data storage
- **Open source community** for inspiration and tools

## 🆘 Troubleshooting

### Common Issues

**❌ "Cannot connect to Ollama"**
```bash
# Make sure Ollama is running
ollama serve

# Verify the model is available
ollama list
```

**❌ "MongoDB connection failed"**  
Don't worry! The app automatically switches to fallback mode with sample data.

**❌ "LLM initialization failed"**
- Ensure Ollama is running on port 11434
- Try pulling the model again: `ollama pull llama3.1:8b`
- Check if the model name matches your installation

---
