import sys
from lights import SmartDeviceAPI, DeviceFactory
from gui import Game, ApiKeyScreen

SCREEN_SIZE = (1600, 900)


def main():
    # ── step 1: collect API key via retro prompt ───────────────────
    key_screen = ApiKeyScreen(SCREEN_SIZE)
    api_key = key_screen.run()

    if api_key is None:
        sys.exit(0)

    # ── step 2: fetch devices from Govee API ──────────────────────
    try:
        govee_api = SmartDeviceAPI(api_key)
        response = govee_api.response
    except Exception as e:
        print(f"Failed to connect to Govee API: {e}")
        sys.exit(1)

    device_factory = DeviceFactory(response, api_key)
    device_factory.parse_response()
    available_govee_devices = device_factory.constructed_devices

    # ── step 3: launch control panel ──────────────────────────────
    game = Game(available_govee_devices, SCREEN_SIZE)
    game.run_loop()


if __name__ == "__main__":
    main()
