# Web Scraper and Weather App

Two small Python command-line projects using `requests`; the scraper also uses
BeautifulSoup to inspect and extract page content.

## Setup

```powershell
py -m pip install -r requirements.txt
```

## Scrape headlines or quotes

Hacker News headlines are the default source. Results are saved as clean text
in `scraped_items.txt`.

```powershell
py scraper.py
py scraper.py --source quotes --limit 5 --output quotes.txt
py scraper.py --source tech --format json --output headlines.json
```

The scraper uses Hacker News and the Quotes to Scrape practice website. It
checks HTTP status codes, uses a request timeout, and reports request or
extraction failures.

## Get live weather

Create an API key at [OpenWeather](https://openweathermap.org/api), then set it
in the current PowerShell session:

```powershell
$env:OPENWEATHER_API_KEY = "your_api_key"
py weather_app.py London
py weather_app.py Tokyo --format json --output tokyo_weather.json
```

The weather app requests current conditions and the next five forecast periods
from OpenWeather's free 5-day/3-hour forecast endpoint. Temperatures are
reported in Celsius. The API key is read from the environment, not stored in
the project.
