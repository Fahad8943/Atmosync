# Live Weather Dashboard

View temperature, wind speed and observation time for Mumbai, Delhi and Bengaluru. The dashboard updates every 30 seconds without a page refresh.

## Set up Pingloop

1. [Create a Pingloop account](https://pingloop.dev/register), verify your email and sign in.
2. Click **New app**, name it `weather-live`, select **Development** in London and click **Create app**. If you already have an app, open it instead.
3. Find **Keys** on the app page. Keep the app ID, key and secret handy for the terminal. Use all three from the same app.

The project already includes the connection settings from the [Pingloop quick start](https://pingloop.dev/docs/quick-start/javascript). You only need a Pingloop account. No separate Pusher account or code changes are needed.

## Connect and run on Windows

Install Python 3.10 or newer. Download or clone this repository and open PowerShell in the folder containing `weather.py`.

```powershell
py -m pip install -r requirements.txt
py weather.py --prompt
```

Enter the app ID, key and secret when prompted. Press Enter after each value. The key and secret stay hidden as you type. Keep credentials out of GitHub and screen recordings.

Leave the terminal running and open [the dashboard](http://127.0.0.1:8000/). Select a city or click **All cities** to compare all three. Press Ctrl+C in the terminal to stop.

## Check the connection

- **Terminal** — Look for `Published` about every 30 seconds.
- **Browser** — Wait for **Live via Pingloop** and check that **Last update** advances. The weather readings may stay the same.
- **Pingloop** — Open your app’s **Console**, type `weather` in **Watch a channel** and press Enter. The next `weather-update` event should contain all three cities.

If publishing fails, press Ctrl+C, check the credentials in **Keys** and run `py weather.py --prompt` again.

## How it works

Python fetches weather from [Open-Meteo](https://open-meteo.com/) without an API key. It checks the readings and keeps processing other cities if one request fails. Missing values appear as a dash.

The Pusher Python library sends one `weather-update` event to the `weather` channel through `api-uk.pingloop.dev`. The browser uses the public app key to subscribe to that channel over a secure WebSocket at `ws-uk.pingloop.dev`. Both connections use port 443. The secret stays in Python.
