from crewai.tools import tool
import requests
import json
import os
from typing import Dict, Any
from datetime import datetime


@tool("Get Weather Data")
def get_weather_data(city: str, country_code: str = "") -> str:
    """
    Fetch current weather data from OpenWeatherMap API for a specific city.
    
    Args:
        city: Name of the city (e.g., "Turin", "London")
        country_code: Optional 2-letter country code (e.g., "IT", "US", "GB")
    
    Returns:
        JSON string containing weather data with temperature, conditions, humidity, wind, etc.
    """
    try:
        # Get API key from environment variable
        api_key = os.getenv('OPENWEATHER_API_KEY')
        if not api_key:
            return json.dumps({
                "error": "OpenWeatherMap API key not found. Please set OPENWEATHER_API_KEY environment variable."
            })
        
        # Build location query
        location = f"{city},{country_code}" if country_code else city
        
        # OpenWeatherMap API endpoint
        url = "http://api.openweathermap.org/data/2.5/weather"
        params = {
            'q': location,
            'appid': api_key,
            'units': 'metric'  # Use Celsius
        }
        
        # Make API request
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        # Return the JSON data as string
        weather_data = response.json()
        return json.dumps(weather_data, indent=2)
        
    except requests.exceptions.RequestException as e:
        return json.dumps({
            "error": f"Failed to fetch weather data: {str(e)}"
        })
    except Exception as e:
        return json.dumps({
            "error": f"Unexpected error: {str(e)}"
        })


@tool("Parse Weather Data")
def parse_weather_data(weather_json: str) -> str:
    """
    Parse weather JSON data and extract key information in a readable format.
    
    Args:
        weather_json: JSON string containing weather data from OpenWeatherMap API
    
    Returns:
        Formatted weather information as a readable string
    """
    try:
        # Parse JSON data
        data = json.loads(weather_json)
        
        # Check for error in data
        if "error" in data:
            return f"Error in weather data: {data['error']}"
        
        # Extract key information
        location = f"{data['name']}, {data['sys']['country']}"
        coordinates = f"{data['coord']['lat']}, {data['coord']['lon']}"
        
        # Temperature information
        temp_current = data['main']['temp']
        temp_feels_like = data['main']['feels_like']
        temp_min = data['main']['temp_min']
        temp_max = data['main']['temp_max']
        
        # Weather conditions
        weather_main = data['weather'][0]['main']
        weather_description = data['weather'][0]['description']
        
        # Other conditions
        humidity = data['main']['humidity']
        pressure = data['main']['pressure']
        visibility = data.get('visibility', 0) / 1000  # Convert to km
        
        # Wind information
        wind_speed = data.get('wind', {}).get('speed', 0)
        wind_deg = data.get('wind', {}).get('deg', 0)
        
        # Clouds and rain
        cloudiness = data.get('clouds', {}).get('all', 0)
        rain_1h = data.get('rain', {}).get('1h', 0)
        
        # Sunrise and sunset
        sunrise = datetime.fromtimestamp(data['sys']['sunrise']).strftime('%H:%M:%S')
        sunset = datetime.fromtimestamp(data['sys']['sunset']).strftime('%H:%M:%S')
        
        # Format the output
        parsed_weather = f"""
Weather Information for {location}
Coordinates: {coordinates}

🌡️ Temperature:
  Current: {temp_current}°C (feels like {temp_feels_like}°C)
  Min/Max: {temp_min}°C / {temp_max}°C

☁️ Conditions:
  Main: {weather_main}
  Description: {weather_description.title()}
  Cloudiness: {cloudiness}%

💨 Wind:
  Speed: {wind_speed} m/s
  Direction: {wind_deg}°

💧 Atmospheric:
  Humidity: {humidity}%
  Pressure: {pressure} hPa
  Visibility: {visibility} km

🌧️ Precipitation:
  Rain (last 1h): {rain_1h} mm

🌅 Sun Times:
  Sunrise: {sunrise}
  Sunset: {sunset}

📅 Last Updated: {datetime.fromtimestamp(data['dt']).strftime('%Y-%m-%d %H:%M:%S')}
"""
        
        return parsed_weather.strip()
        
    except json.JSONDecodeError:
        return "Error: Invalid JSON data provided"
    except KeyError as e:
        return f"Error: Missing required field in weather data: {str(e)}"
    except Exception as e:
        return f"Error parsing weather data: {str(e)}"


# Caching strategy for weather tools
def weather_cache_strategy(arguments: dict, result: str) -> bool:
    """
    Custom caching logic for weather data.
    Cache successful results for 10 minutes to reduce API calls.
    """
    # Don't cache error results
    if "error" in result.lower():
        return False
    
    # Cache successful weather data
    return True

# Apply caching to weather tools
get_weather_data.cache_function = weather_cache_strategy
parse_weather_data.cache_function = weather_cache_strategy
