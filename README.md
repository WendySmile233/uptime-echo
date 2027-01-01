# uptime-echo

A harmless always-on trial service. No secrets, no outbound requests,
no proxying. `GET /` reports process uptime and request count;
`GET /healthz` returns `ok`. Used to verify whether a free container
host really keeps the process awake and how it counts requests.
