"""Constants for the Niu integration."""

ACCOUNT_BASE_URL = "https://account-fk.niu.com"
LOGIN_URI = "/v3/api/oauth2/token"
API_BASE_URL = "https://app-api-fk.niu.com"
MOTOR_BATTERY_API_URI = "/v3/motor_data/battery_info"
MOTOR_INDEX_API_URI = "/v5/scooter/motor_data/index_info"
MOTOINFO_LIST_API_URI = "/v5/scooter/list"
MOTOINFO_ALL_API_URI = "/motoinfo/overallTally"
TRACK_LIST_API_URI = "/v5/track/list/v2"
CMD_API_URI = "/v5/cmd/creat"
ALIGN_API_URI = "/v5/scooter/car_machine/align"
SOUND_API_URI = "/v5/scooter/sound/theme"

# (connect, read) timeout in seconds for every Niu cloud request. Without it a
# connection that dies mid-request (e.g. a flaky mobile uplink) blocks the
# executor thread forever, so the coordinator silently never polls again.
REQUEST_TIMEOUT = (10, 30)

CMD_ACC_ON = "acc_on"
CMD_ACC_OFF = "acc_off"
CMD_FORTIFICATION_ON = "fortification_on"
CMD_FORTIFICATION_OFF = "fortification_off"

DOMAIN = "niu"
CONF_USERNAME = "username"
CONF_PASSWORD = "password"
CONF_SCOOTER_ID = "scooter_id"
CONF_AUTH = "conf_auth"
CONF_UPDATE_INTERVAL = "update_interval"

DEFAULT_SCOOTER_ID = 0

# How often the Niu cloud API is polled, in minutes. Adjustable at runtime through
# the (disabled-by-default) "Update Interval" number entity, e.g. to throttle
# requests overnight; the chosen value is persisted in the config entry's options.
DEFAULT_UPDATE_INTERVAL = 10
MIN_UPDATE_INTERVAL = 1
MAX_UPDATE_INTERVAL = 1440

# Newer Niu models (e.g. dual/triple swappable-battery scooters) can report
# up to three battery compartments in the battery_info API response.
BATTERY_COMPARTMENTS = ("A", "B", "C")
