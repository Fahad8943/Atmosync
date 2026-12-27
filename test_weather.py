import unittest
from unittest.mock import Mock, patch
import requests
import weather


class WeatherTests(unittest.TestCase):
    def test_fields_and_zero(self):
        row = weather.clean("Delhi", {"current": {"temperature_2m": 0,
            "wind_speed_10m": 3.14, "time": "2026-12-25T10:30", "extra": 4}})
        self.assertEqual(row, {"city": "Delhi", "temperature": 0,
                         "wind": 3.1, "time": "2026-12-25T10:30:00Z"})

    def test_bad_values(self):
        for data in (None, {}, {"current": {"time": "invalid",
                     "wind_speed_10m": -2, "temperature_2m": float("nan")}}):
            self.assertEqual(weather.clean("Delhi", data),
                dict(city="Delhi", wind=None, temperature=None, time=None))

    @patch("weather.requests.get")
    def test_failures(self, get):
        get.side_effect = [requests.Timeout(), requests.HTTPError(), ValueError()]
        client = Mock()
        weather.update(client)
        client.trigger.assert_called_once_with("weather", "weather-update", weather.latest)
        self.assertEqual(len(weather.latest["cities"]), 3)

    @patch("weather.fetch", return_value={})
    def test_publish_recovers(self, fetch):
        client = Mock()
        client.trigger.side_effect = [RuntimeError(), None]
        weather.update(client)
        weather.update(client)
        self.assertEqual(client.trigger.call_count, 2)

    @patch("weather.load_dotenv")
    @patch("weather.ThreadingHTTPServer", side_effect=KeyboardInterrupt)
    @patch("weather.pusher.Pusher")
    def test_pingloop_configuration(self, sdk, server, dotenv):
        import secrets
        env = {"PINGLOOP_APP_ID": "123", "PINGLOOP_KEY": secrets.token_hex(8),
               "PINGLOOP_SECRET": secrets.token_hex(16)}
        with patch.dict("os.environ", env), patch("sys.argv", ["weather.py"]):
            with self.assertRaises(KeyboardInterrupt):
                weather.main()
        sdk.assert_called_once_with(app_id="123", key=env["PINGLOOP_KEY"],
            secret=env["PINGLOOP_SECRET"], host="api-uk.pingloop.dev",
            port=443, ssl=True, timeout=5)
        self.assertEqual(weather.public_config, {"key": env["PINGLOOP_KEY"]})
        weather.public_config.clear()

    @patch("weather.ThreadingHTTPServer", side_effect=KeyboardInterrupt)
    @patch("weather.pusher.Pusher")
    def test_prompt_does_not_save_keys(self, sdk, server):
        import secrets
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            root = weather.Path(folder)
            key, secret = secrets.token_hex(8), secrets.token_hex(16)
            with patch.object(weather, "ROOT", root), patch("sys.argv", ["weather.py", "--prompt"]), \
                    patch("builtins.input", return_value="123"), \
                    patch("weather.getpass", side_effect=[key, secret]):
                with self.assertRaises(KeyboardInterrupt):
                    weather.main()
            self.assertEqual(list(root.iterdir()), [])
            self.assertEqual(weather.public_config, {"key": key})
            self.assertEqual(sdk.call_args.kwargs["secret"], secret)
            weather.public_config.clear()
