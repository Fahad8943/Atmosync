# Pingloop feedback • Weather trial

## Which host should I use?

On the [homepage](https://pingloop.dev/#regions), the section about regions says that clients and servers share a host and keys. I opened the [JavaScript quick start](https://pingloop.dev/docs/quick-start/javascript) and selected the Python example. The examples give two different hostnames.

| Component | Host in the quick start | Credentials |
| --- | --- | --- |
| Python publisher | api-uk.pingloop.dev | App ID, key and secret |
| Browser subscriber | ws-uk.pingloop.dev | Public key only |

I followed the examples. Please consider showing these two rows together on the homepage and explaining that both endpoints serve the same region. It would also help to state here that the app secret must stay on the server.

This is a documentation inconsistency. I have not established whether using one hostname for both connections would fail.

## Verification scope

The local preview uses Open-Meteo directly through Python. Seeing weather cards in preview does not verify Pingloop delivery. For a live check, run without --preview, open two tabs, and compare incoming weather-update events with the Pingloop debug console. Record any errors without including keys or signed URLs.

## Console test on 25 December 2026

I created a Development app in London and replayed a batch of three previously collected readings through the console. The log confirmed subscription to weather at 16:17:11 and showed both the sent event and the incoming weather-update with matching data at 16:17:16 (console clock). This verifies console delivery. The Python publisher and HTML subscriber still need a joint live test.

## Watching the right channel

Changing the Channel field under Send an event from test-channel to weather left Live events listening to test-channel. That separation is useful for debugging, but a first-time user can easily miss the extra step. I typed weather in Watch a channel and pressed Enter. A short hint or a “Watch this channel” button beside the send form would make the connection clearer.

## Email verification

After verification, the shared browser still showed the verification prompt. A single reload opened the dashboard. I could not tell whether the page was expected to refresh automatically. A link saying “Already verified? Continue to dashboard” would help.
