# Weather App with CrewAI

A comprehensive weather application built with CrewAI that uses two specialized agents to fetch real-time weather data from OpenWeatherMap API and generate detailed markdown reports.

## 📋 Table of Contents

- [Overview](#overview)
- [Project Structure](#project-structure)
- [File-by-File Explanation](#file-by-file-explanation)
- [How It Works](#how-it-works)
- [Setup Instructions](#setup-instructions)
- [Usage Examples](#usage-examples)
- [API Documentation](#api-documentation)
- [Troubleshooting](#troubleshooting)

## 🌤️ Overview

This weather application demonstrates a multi-agent system using CrewAI where:

1. **Weather Data Collector Agent** - Fetches raw weather data from OpenWeatherMap API
2. **Weather Report Generator Agent** - Creates professional markdown reports from the collected data

The app supports both city-based and coordinate-based weather lookups and includes intelligent caching to minimize API calls.

## 📁 Project Structure

```
weather_app/
├── src/
│   └── weather_app/
│       ├── __init__.py                 # Main package initialization
│       ├── main.py                     # Entry point and execution logic
│       ├── crew.py                     # CrewAI agents and tasks definition
│       ├── config/
│       │   ├── __init__.py            # Config package initialization
│       │   ├── agents.yaml            # Agent configurations
│       │   └── tasks.yaml             # Task definitions
│       └── tools/
│           ├── __init__.py            # Tools package initialization
│           └── custom_tool.py         # Weather API tools implementation
├── pyproject.toml                     # Project dependencies and configuration
├── .env.example                       # Environment variables template
├── .env                              # Environment variables (API keys)
├── uv.lock                           # Dependency lock file
├── weather_report.md                 # Generated weather report output
└── README.md                         # This file
```

## 📖 File-by-File Explanation

### 🚀 `src/weather_app/main.py`

**Purpose**: Entry point for the application that initializes the CrewAI workflow.

**Key Components**:

```python
#!/usr/bin/env python
import sys
import warnings
import os
from dotenv import load_dotenv
from datetime import datetime
from weather_app.crew import WeatherApp

# Load environment variables from .env file
load_dotenv()

def run():
    """Main execution function"""
    inputs = {
        'place': 'Turin',           # Target city
        'country': 'Italy',         # Country name
        'location': 'Turin, Italy', # Combined location string
        'latitude': 45.133,         # Optional: precise coordinates
        'longitude': 7.367,         # Optional: precise coordinates
        'current_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    
    try:
        WeatherApp().crew().kickoff(inputs=inputs)
    except Exception as e:
        raise Exception(f"An error occurred while running the crew: {e}")
```

**What it does**:
- Loads environment variables (API keys)
- Defines input parameters for the agents
- Initiates the CrewAI workflow
- Handles errors gracefully

**Customization**:
- Change `place`, `country` to target different locations
- Add `latitude`/`longitude` for precise coordinate-based lookups
- Modify date format as needed

### 🤖 `src/weather_app/crew.py`

**Purpose**: Defines the CrewAI agents, tasks, and workflow orchestration.

**Key Components**:

```python
from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from weather_app.tools.custom_tool import get_weather_data, parse_weather_data

@CrewBase
class WeatherApp():
    """Weather application crew with two specialized agents"""
    
    @agent
    def weather_data_collector(self) -> Agent:
        """Agent responsible for fetching weather data"""
        return Agent(
            config=self.agents_config['weather_data_collector'],
            verbose=True,
            tools=[get_weather_data, parse_weather_data]  # Available tools
        )

    @agent 
    def weather_report_generator(self) -> Agent:
        """Agent responsible for creating markdown reports"""
        return Agent(
            config=self.agents_config['weather_report_generator'],
            verbose=True
        )

    @task
    def weather_data_collection_task(self) -> Task:
        """Task for collecting weather information"""
        return Task(
            config=self.tasks_config['weather_data_collection_task'],
        )

    @task
    def weather_report_generation_task(self) -> Task:
        """Task for generating weather reports"""
        return Task(
            config=self.tasks_config['weather_report_generation_task'],
            output_file='weather_report.md'  # Output file
        )

    @crew
    def crew(self) -> Crew:
        """Creates and configures the weather crew"""
        return Crew(
            agents=self.agents,           # Auto-created from @agent decorators
            tasks=self.tasks,             # Auto-created from @task decorators
            process=Process.sequential,   # Tasks run in sequence
            verbose=True
        )
```

**What it does**:
- Defines two specialized agents with different roles
- Creates tasks that the agents will execute
- Establishes a sequential workflow (data collection → report generation)
- Integrates custom weather tools with the first agent

### 🛠️ `src/weather_app/tools/custom_tool.py`

**Purpose**: Custom tools that interact with the OpenWeatherMap API.

**Key Tools**:

#### 1. `get_weather_data()` Tool

```python
@tool("Get Weather Data by City or Coordinates")
def get_weather_data(city: Optional[str] = None, country_code: Optional[str] = None, 
                    latitude: Optional[float] = None, longitude: Optional[float] = None) -> str:
    """
    Fetches weather data from OpenWeatherMap API
    Supports both city-based and coordinate-based lookups
    """
    api_key = os.getenv('OPENWEATHER_API_KEY')
    base_url = "http://api.openweathermap.org/data/2.5/weather"
    
    # Build query parameters based on input type
    if latitude is not None and longitude is not None:
        # Use coordinates (more precise)
        params = {'lat': latitude, 'lon': longitude, 'appid': api_key, 'units': 'metric'}
    elif city:
        # Use city name
        params = {'q': f"{city},{country_code}" if country_code else city, 'appid': api_key, 'units': 'metric'}
    
    # Make API request and return JSON
    response = requests.get(base_url, params=params, timeout=10)
    return json.dumps(response.json(), indent=2)
```

**Features**:
- Flexible input: accepts city names OR coordinates
- Error handling for network issues and invalid responses
- Returns structured JSON data matching OpenWeatherMap format
- Uses metric units (Celsius) by default

#### 2. `parse_weather_data()` Tool

```python
@tool("Parse Weather JSON Data")  
def parse_weather_data(weather_json: str) -> str:
    """
    Converts raw JSON weather data into human-readable format
    """
    data = json.loads(weather_json)
    
    # Extract and format key information
    location = f"{data['name']}, {data['sys']['country']}"
    coordinates = f"{data['coord']['lat']}°N, {data['coord']['lon']}°E"
    temperature = f"{data['main']['temp']}°C (feels like {data['main']['feels_like']}°C)"
    
    # Format comprehensive weather report
    formatted_weather = f"""
🌍 **Location**: {location} 
📍 **Coordinates**: {coordinates}
🌤️ **Current Weather**: {data['weather'][0]['main']} - {data['weather'][0]['description']}
🌡️ **Temperature**: {temperature}
💧 **Humidity**: {data['main']['humidity']}%
💨 **Wind**: {data['wind']['speed']} m/s at {data['wind']['deg']}°
    """
    return formatted_weather
```

**Features**:
- Parses complex JSON into readable text
- Extracts all key weather parameters
- Uses emojis for visual appeal
- Handles missing data gracefully

#### 3. Caching Strategy

```python
def weather_cache_strategy(arguments: dict, result: str) -> bool:
    """Cache successful results but not errors"""
    return not result.startswith("Error:")

# Apply caching to reduce API calls
get_weather_data.cache_function = weather_cache_strategy
parse_weather_data.cache_function = weather_cache_strategy
```

**Benefits**:
- Reduces API calls by caching successful results
- Improves performance for repeated queries
- Doesn't cache error responses

### ⚙️ `src/weather_app/config/agents.yaml`

**Purpose**: Defines the behavior and characteristics of each agent.

```yaml
weather_data_collector:
  role: Weather Data Collector
  goal: >
    Fetch and collect real-time weather data from OpenWeatherMap API 
    for specified locations
  backstory: >
    You are a specialized weather data collection agent with access to 
    the OpenWeatherMap API. Your primary responsibility is to retrieve 
    accurate and current weather information including temperature, 
    humidity, wind conditions, precipitation, and atmospheric data.

weather_report_generator:
  role: Weather Report Generator  
  goal: >
    Generate comprehensive weather reports in markdown format based on 
    collected weather data
  backstory: >
    You are an expert weather report writer who specializes in creating 
    detailed, well-formatted weather reports in markdown. You take raw 
    weather data and transform it into professional, easy-to-read reports.
```

**Key Elements**:
- **Role**: Defines what the agent is
- **Goal**: Specifies what the agent should accomplish
- **Backstory**: Provides context and personality to guide agent behavior

### 📋 `src/weather_app/config/tasks.yaml`

**Purpose**: Defines specific tasks that agents must complete.

```yaml
weather_data_collection_task:
  description: >
    Collect comprehensive weather data for {place}, {country} using the 
    OpenWeatherMap API. Use the get_weather_data tool to fetch raw weather 
    JSON data, then use the parse_weather_data tool to convert it into a 
    readable format.
    
    Steps to follow:
    1. Use get_weather_data tool with "{place}" as the city name
    2. Use parse_weather_data tool to convert JSON response
    3. Ensure all weather parameters are captured
    4. Verify data quality and completeness
    
  expected_output: >
    Complete parsed weather information for {location} including:
    - Location details with coordinates
    - Current temperature and feels-like temperature
    - Weather conditions and description
    - Wind speed and direction
    - Humidity and atmospheric pressure
    
  agent: weather_data_collector

weather_report_generation_task:
  description: >
    Create a comprehensive weather report in markdown format for {location} 
    based on the weather data collected by the weather_data_collector agent.
    
    Your report should include:
    1. Clear title with "{location}" and current date
    2. Executive summary of current conditions
    3. Detailed weather breakdown with markdown formatting
    4. Temperature analysis and comfort assessment
    5. Wind conditions and implications
    
  expected_output: >
    A well-structured weather report in markdown format saved as weather_report.md
    
  agent: weather_report_generator
```

**Key Features**:
- **Variable substitution**: Uses `{place}`, `{country}`, `{location}` from inputs
- **Step-by-step instructions**: Clear guidance for agents
- **Expected outputs**: Defines success criteria
- **Agent assignment**: Links tasks to specific agents

### 📦 `pyproject.toml`

**Purpose**: Project configuration and dependency management.

```toml
[project]
name = "weather_app"
version = "0.1.0"
description = "weather_app using crewAI"
requires-python = ">=3.10,<3.14"
dependencies = [
    "crewai[tools]>=0.175.0,<1.0.0",  # CrewAI framework
    "requests>=2.31.0",                # HTTP requests for API calls
    "python-dotenv>=1.0.0"             # Environment variable management
]

[project.scripts]
weather_app = "weather_app.main:run"   # CLI entry point
run_crew = "weather_app.main:run"      # Alternative CLI command

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/weather_app"]         # Package location for build system

[tool.crewai]
type = "crew"                          # Identifies this as a CrewAI project
```

**Key Sections**:
- **Dependencies**: Required packages for the application
- **Scripts**: Command-line entry points
- **Build configuration**: How to package the application
- **CrewAI settings**: Framework-specific configuration

### 🔒 `.env` Configuration

**Purpose**: Stores sensitive API keys and configuration.

```bash
# Gemini API Key (for LLM processing)
GEMINI_API_KEY=AIzaSyYourActualGeminiAPIKeyHere

# OpenWeatherMap API Key (for weather data)  
OPENWEATHER_API_KEY=your_openweathermap_api_key_here

# Model configuration
MODEL=gemini/gemini-2.0-flash-001
```

**Security Notes**:
- Never commit `.env` to version control
- Use `.env.example` as a template
- Keep API keys secure and rotate them regularly

## 🔄 How It Works

### 1. **Initialization** (`main.py`)
```
┌─────────────────┐
│ Load .env vars  │
├─────────────────┤
│ Define inputs   │
├─────────────────┤
│ Start CrewAI    │
└─────────────────┘
```

### 2. **Agent Creation** (`crew.py`)
```
┌────────────────────────────────┐
│ Weather Data Collector Agent   │
├────────────────────────────────┤
│ - Tools: get_weather_data,     │
│          parse_weather_data    │
│ - Role: API data collection    │
└────────────────────────────────┘
                │
                ▼
┌────────────────────────────────┐
│ Weather Report Generator Agent │
├────────────────────────────────┤
│ - Tools: None (uses context)   │
│ - Role: Markdown report writer │
└────────────────────────────────┘
```

### 3. **Task Execution Flow**
```
┌─────────────────────────────────────┐
│ Task 1: Weather Data Collection     │
├─────────────────────────────────────┤
│ 1. Call get_weather_data()         │
│ 2. Get JSON from OpenWeatherMap    │
│ 3. Call parse_weather_data()       │
│ 4. Convert to readable format      │
│ 5. Return structured weather info  │
└─────────────────────────────────────┘
                │
                ▼
┌─────────────────────────────────────┐
│ Task 2: Weather Report Generation   │
├─────────────────────────────────────┤
│ 1. Receive weather data from Task 1│
│ 2. Analyze and structure data      │
│ 3. Create markdown report          │
│ 4. Save to weather_report.md       │
└─────────────────────────────────────┘
```

### 4. **API Integration Details**

#### OpenWeatherMap API Call Structure:
```python
# City-based lookup
GET http://api.openweathermap.org/data/2.5/weather?q=Turin,IT&appid=KEY&units=metric

# Coordinate-based lookup  
GET http://api.openweathermap.org/data/2.5/weather?lat=45.133&lon=7.367&appid=KEY&units=metric
```

#### Response Format:
```json
{
   "coord": {"lon": 7.367, "lat": 45.133},
   "weather": [{"main": "Rain", "description": "moderate rain"}],
   "main": {"temp": 11.0, "feels_like": 9.8, "humidity": 60},
   "wind": {"speed": 4.09, "deg": 121},
   "sys": {"country": "IT", "sunrise": 1726636384},
   "name": "Province of Turin"
}
```

## 🚀 Setup Instructions

### 1. **Prerequisites**
- Python 3.10+ 
- uv (recommended) or pip
- OpenWeatherMap API key
- Gemini API key

### 2. **Installation**
```bash
# Clone or download the project
cd weather_app

# Install dependencies
uv sync
# OR
pip install -r requirements.txt
```

### 3. **API Key Setup**
```bash
# Copy environment template
cp .env.example .env

# Edit .env with your actual API keys
GEMINI_API_KEY=AIzaSyYourActualGeminiAPIKeyHere
OPENWEATHER_API_KEY=your_openweathermap_api_key_here
```

### 4. **Get API Keys**

#### OpenWeatherMap API:
1. Visit [OpenWeatherMap API](https://openweathermap.org/api)
2. Sign up for free account
3. Go to API Keys section
4. Copy your key
5. **Free tier**: 1,000 calls/day, 60 calls/minute

#### Gemini API:
1. Visit [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Sign in with Google account
3. Click "Create API Key"
4. Copy the key (starts with `AIza`)

### 5. **Run the Application**
```bash
# Using CrewAI CLI (recommended)
crewai run

# OR using uv
uv run python -m weather_app.main

# OR using Python directly
python src/weather_app/main.py
```

## 💡 Usage Examples

### Example 1: Default City (Turin, Italy)
```python
inputs = {
    'place': 'Turin',
    'country': 'Italy', 
    'location': 'Turin, Italy'
}
```

### Example 2: Different City
```python
inputs = {
    'place': 'London',
    'country': 'United Kingdom',
    'location': 'London, UK'
}
```

### Example 3: Using Coordinates
```python
inputs = {
    'latitude': 40.7128,    # New York latitude
    'longitude': -74.0060,  # New York longitude
    'location': 'New York, USA (40.71°N, 74.01°W)'
}
```

### Example 4: Mixed Approach
```python
inputs = {
    'place': 'Paris',
    'country': 'France',
    'location': 'Paris, France',
    'latitude': 48.8566,    # More precise location
    'longitude': 2.3522
}
```

## 📊 Output Example

The application generates a `weather_report.md` file like this:

```markdown
# Weather Report for Turin, Italy

## Current Weather Conditions

🌍 **Location**: Province of Turin, IT  
📍 **Coordinates**: 45.133°N, 7.367°E

### Temperature Analysis
🌡️ **Current Temperature**: 11.0°C (feels like 9.8°C)  
📊 **Temperature Range**: 10.1°C to 13.8°C

### Atmospheric Conditions  
💧 **Humidity**: 60%  
🔽 **Pressure**: 1021 hPa  
👁️ **Visibility**: 10.0 km

### Wind Conditions
💨 **Wind Speed**: 4.09 m/s  
🧭 **Wind Direction**: 121° (ESE)

### Weather Summary
☁️ **Conditions**: Rain - Moderate rain  
🌧️ **Precipitation**: 2.73mm in the last hour

*Report generated on: 2025-09-26 14:30:45*
```

## 🔧 API Documentation

### Custom Tools API

#### `get_weather_data()`
```python
def get_weather_data(
    city: Optional[str] = None,
    country_code: Optional[str] = None, 
    latitude: Optional[float] = None,
    longitude: Optional[float] = None
) -> str
```

**Parameters**:
- `city`: City name (e.g., "Turin", "London")
- `country_code`: 2-letter country code (e.g., "IT", "GB") 
- `latitude`: Latitude coordinate (-90 to 90)
- `longitude`: Longitude coordinate (-180 to 180)

**Returns**: JSON string with weather data

**Usage**:
```python
# City-based
result = get_weather_data("Turin", "IT")

# Coordinate-based  
result = get_weather_data(latitude=45.133, longitude=7.367)
```

#### `parse_weather_data()`
```python
def parse_weather_data(weather_json: str) -> str
```

**Parameters**:
- `weather_json`: JSON string from OpenWeatherMap API

**Returns**: Formatted, human-readable weather information

**Usage**:
```python
json_data = get_weather_data("Turin", "IT")
readable_data = parse_weather_data(json_data)
```

## 🐛 Troubleshooting

### Common Issues and Solutions

#### 1. **Invalid Gemini API Key**
**Error**: `API key not valid. Please pass a valid API key.`

**Solution**:
- Get a valid key from [Google AI Studio](https://aistudio.google.com/app/apikey)
- Ensure key starts with `AIza`
- Update `.env` file with correct key

#### 2. **OpenWeatherMap API Issues**
**Error**: `Error fetching weather data`

**Solutions**:
- Verify API key at [OpenWeatherMap](https://openweathermap.org/api)
- Check rate limits (1,000 calls/day for free tier)
- Ensure city name is spelled correctly
- Try using coordinates instead of city names

#### 3. **Build/Package Issues**
**Error**: `Unable to determine which files to ship inside the wheel`

**Solution**: Ensure `pyproject.toml` has correct package configuration:
```toml
[tool.hatch.build.targets.wheel]
packages = ["src/weather_app"]
```

#### 4. **Import Errors**
**Error**: `ModuleNotFoundError: No module named 'weather_app'`

**Solutions**:
- Run `uv sync` to install dependencies
- Ensure all `__init__.py` files exist
- Check Python path configuration

#### 5. **Permission/Environment Issues**
**Error**: Various permission or environment errors

**Solutions**:
- Use virtual environment: `uv venv && source .venv/bin/activate`
- Check file permissions
- Ensure `.env` file exists and is readable

### Debug Mode

Enable verbose logging by setting environment variable:
```bash
export CREWAI_LOG_LEVEL=DEBUG
crewai run
```

### Testing Individual Components

Test weather tools separately:
```python
from weather_app.tools.custom_tool import get_weather_data, parse_weather_data

# Test API connection
json_data = get_weather_data("London", "GB")
print(json_data)

# Test parsing
readable = parse_weather_data(json_data)  
print(readable)
```

## 🔮 Future Enhancements

### Potential Features:
1. **Multi-day forecasts** - Extend to 5-day weather forecasts
2. **Weather alerts** - Integration with weather warning systems
3. **Historical data** - Compare current weather with historical averages
4. **Multiple locations** - Batch processing for multiple cities
5. **Weather visualization** - Generate charts and graphs
6. **Email reports** - Automated weather report delivery
7. **Web interface** - Flask/FastAPI web frontend
8. **Database storage** - Store historical weather data
9. **Machine learning** - Weather prediction models
10. **Mobile app** - React Native or Flutter app

### Architecture Improvements:
1. **Error recovery** - More robust error handling and retries
2. **Configuration management** - YAML-based configuration files
3. **Logging system** - Comprehensive logging framework
4. **Testing suite** - Unit and integration tests
5. **Docker support** - Containerized deployment
6. **CI/CD pipeline** - Automated testing and deployment

## 📄 License

This project is open source. Feel free to modify and distribute according to your needs.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

---

**Created with ❤️ using CrewAI and OpenWeatherMap API**