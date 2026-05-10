import uiautomator2 as u2
import subprocess
from storage.app.utils.logger import log_error


class UIAutomatorClient:
    def __init__(self, device_id=None):
        self.device = None
        if device_id:
            self.connect(device_id)

    def connect(self, device_id):
        try:
            self.device = u2.connect(device_id)
            return True
        except Exception as err:
            log_error(f"Failed to connect to device {device_id}: {err}")
            return False

    def list_devices(self):
        try:
            result = subprocess.run(["adb", "devices"], capture_output=True, text=True)
            lines = result.stdout.strip().split("\n")[1:]
            devices = [line.split("\t")[0] for line in lines if "\tdevice" in line]
            return devices
        except Exception as err:
            log_error(f"Failed to list devices: {err}")
            return []

    def open_app(self, package):
        try:
            self.device.app_start(package, use_monkey=True)
            return True
        except Exception as err:
            log_error(f"Failed to open app {package}: {err}")
            return False

    def close_app(self, package):
        try:
            self.device.app_stop(package)
            return True
        except Exception as err:
            log_error(f"Failed to close app {package}: {err}")
            return False

    def clear_app_data(self, package):
        try:
            self.device.shell(f"pm clear {package}")
            return True
        except Exception as err:
            log_error(f"Failed to clear app data {package}: {err}")
            return False

    def grant_permissions(self, package):
        try:
            result = self.device.shell(f"dumpsys package {package}").output
            lines = result.strip().split("\n")
            permissions = []

            skip_block = True
            for line in lines:
                if "requested permissions:" in line.lower():
                    skip_block = False
                    continue
                if not skip_block:
                    if "android.permission." in line:
                        perm = line.strip().replace(":", "")
                        if " " in perm:
                            perm = perm.split(" ")[0]
                        permissions.append(perm)
                    elif ":" in line and "requested permissions" not in line.lower():
                        break

            if not permissions:
                log_error(f"No permissions found for {package}")
                return False

            for perm in permissions:
                try:
                    self.device.shell(f"pm grant {package} {perm}")
                except Exception:
                    pass

            return True
        except Exception as err:
            log_error(f"Failed to grant permissions: {err}")
            return False
