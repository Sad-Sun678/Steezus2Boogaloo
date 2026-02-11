import requests



class SmartDeviceAPI:
    """Gets response from api."""
    URL = "https://developer-api.govee.com/v1/devices"

    def __init__(self, api_key):
        self.api_key = api_key
        self.headers = {
            "Govee-API-Key": self.api_key,
            "Content-Type": "application/json"
        }
        self.response = self.get_response()

    def get_response(self):
        response = requests.get(self.URL, headers=self.headers)
        response.raise_for_status()
        data = response.json()
        return data
    def show_raw_response(self):
        """Prints raw response for debug"""
        for line in self.response:
            print(line)
    def show_devices(self):
        """Lists all devices found by request for debug"""
        for line in self.response['data']['devices']:
            print(f"Data:{line}")
    def show_message(self):
        """Shows response codes for debug"""
        print(f"Message: {self.response['message']}")

class DeviceMessenger:
    URL = "https://developer-api.govee.com/v1/devices/control"

    def __init__(self, api_key):
        self.headers = {
            "Govee-API-Key": api_key,
            "Content-Type": "application/json"
        }

    def send(self, cmd, device_mac, device_model):
        payload = {
            "device": device_mac,
            "model": device_model,
            "cmd": cmd
        }

        r = requests.put(self.URL, json=payload, headers=self.headers)
        if r.status_code == 429:
            return {"code": 429, "message": "Rate limited -- wait a moment"}
        if not r.text.strip():
            return {"code": r.status_code, "message": "Empty response from API"}
        try:
            return r.json()
        except requests.exceptions.JSONDecodeError:
            return {"code": r.status_code, "message": f"Invalid response: {r.text[:100]}"}


class SmartDevice:
    def __init__(self, device_mac,
                 device_model, device_name,
                 is_controllable, controllable_properties,
                 is_retrievable, commands_supported,
                 api_key):

        self.device_mac = device_mac
        self.device_model = device_model
        self.device_name = device_name
        self.is_controllable = is_controllable
        self.controllable_properties = controllable_properties
        self.is_retrievable = is_retrievable
        self.commands_supported = commands_supported
        self.messenger = DeviceMessenger(api_key)
        self.is_on = False

    def turn_on(self):
        result = self.messenger.send(
            {"name": "turn", "value": "on"},
            self.device_mac,
            self.device_model
        )
        if isinstance(result, dict) and result.get("code") == 200:
            self.is_on = True
        return result

    def turn_off(self):
        result = self.messenger.send(
            {"name": "turn", "value": "off"},
            self.device_mac,
            self.device_model
        )
        if isinstance(result, dict) and result.get("code") == 200:
            self.is_on = False
        return result

    def set_brightness(self, value):
        """Set brightness 0-100"""
        value = max(0, min(100, value))
        return self.messenger.send(
            {"name": "brightness", "value": value},
            self.device_mac,
            self.device_model
        )

    def set_color(self, r, g, b):
        """Set RGB color"""
        return self.messenger.send(
            {"name": "color", "value": {"r": r, "g": g, "b": b}},
            self.device_mac,
            self.device_model
        )

    def set_color_temp(self, kelvin):
        """Set color temperature in Kelvin"""
        return self.messenger.send(
            {"name": "colorTem", "value": kelvin},
            self.device_mac,
            self.device_model
        )


class DeviceFactory:
    def __init__(self, response, api_key):
        self.response = response
        self.api_key = api_key
        self.constructed_devices = []

    def parse_response(self):
        """Parse API response fields and call constructor"""
        for line in self.response['data']['devices']:
            device_mac = line['device']
            device_model = line['model']
            device_name = line['deviceName']
            is_controllable = line['controllable']
            controllable_properties = line['properties']
            is_retrievable = line['retrievable']
            supported_commands = line['supportCmds']
            # if the device is retrievable True --> construct an object
            if is_retrievable:
                smart_device = self.build_device(device_mac, device_model, device_name,
                                  is_controllable, controllable_properties,
                                  is_retrievable, supported_commands)
                self.constructed_devices.append(smart_device)

    def build_device(self, mac, model,
                     name, controllable,
                     properties, retrievable,
                     commands):
        """Constructs a Smart Device Object"""
        device = SmartDevice(mac, model,
                    name, controllable,
                    properties, retrievable,
                    commands, self.api_key)
        return device
