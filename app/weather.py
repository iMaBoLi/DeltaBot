import httpx
WMO={0:"Clear sky",1:"Mainly clear",2:"Partly cloudy",3:"Overcast",45:"Fog",48:"Rime fog",51:"Light drizzle",53:"Moderate drizzle",55:"Dense drizzle",56:"Freezing drizzle",57:"Heavy freezing drizzle",61:"Slight rain",63:"Moderate rain",65:"Heavy rain",66:"Freezing rain",67:"Heavy freezing rain",71:"Slight snow",73:"Moderate snow",75:"Heavy snow",77:"Snow grains",80:"Rain showers",81:"Moderate rain showers",82:"Violent rain showers",85:"Snow showers",86:"Heavy snow showers",95:"Thunderstorm",96:"Thunderstorm with hail",99:"Thunderstorm with heavy hail"}
async def get_weather(city,language="en"):
    async with httpx.AsyncClient(timeout=15,headers={"User-Agent":"DeltaBot/1.0"}) as client:
        geo=await client.get("https://geocoding-api.open-meteo.com/v1/search",params={"name":city,"count":5,"language":"fa" if language=="fa" else "en","format":"json"})
        geo.raise_for_status(); results=geo.json().get("results") or []
        if not results: return None
        place=results[0]
        res=await client.get("https://api.open-meteo.com/v1/forecast",params={"latitude":place["latitude"],"longitude":place["longitude"],"current":"temperature_2m,relative_humidity_2m,apparent_temperature,is_day,precipitation,rain,showers,snowfall,weather_code,cloud_cover,pressure_msl,surface_pressure,wind_speed_10m,wind_direction_10m,wind_gusts_10m","daily":"weather_code,temperature_2m_max,temperature_2m_min,sunrise,sunset,uv_index_max,precipitation_probability_max,precipitation_sum,wind_speed_10m_max","forecast_days":3,"timezone":"auto"})
        res.raise_for_status()
        return {"place":place,"data":res.json()}
