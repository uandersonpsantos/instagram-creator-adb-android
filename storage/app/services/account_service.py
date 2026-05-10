import time
import subprocess
import concurrent.futures
from storage.app.external.uiautomator_client import UIAutomatorClient
from storage.app.services.instagram_service import InstagramService
from storage.app.utils.logger import configure_logger, log_info, log_success, log_error
from storage.config.settings import get_settings

settings = get_settings()


def rotate_emulators(main_client):
    log_info("--- ROTATING EMULATOR DATA (DNCONSOLE) ---")

    for i in range(settings.EMULATOR_COUNT):
        try:
            subprocess.run([settings.DNCONSOLE_PATH, "quit", "--index", str(i)], capture_output=True)
        except Exception as e:
            log_error(f"Error closing emulator {i}: {e}")

    log_info("Waiting for emulators to shut down (10s)...")
    time.sleep(10)

    for i in range(settings.EMULATOR_COUNT):
        try:
            subprocess.run(
                [
                    settings.DNCONSOLE_PATH,
                    "modify",
                    "--index",
                    str(i),
                    "--manufacturer",
                    "auto",
                    "--model",
                    "auto",
                    "--imei",
                    "auto",
                    "--imsi",
                    "auto",
                    "--androidid",
                    "auto",
                    "--mac",
                    "auto",
                ],
                capture_output=True,
            )
        except Exception as e:
            log_error(f"Error modifying emulator {i}: {e}")

    log_info("Waiting for changes to apply (5s)...")
    time.sleep(5)

    for i in range(settings.EMULATOR_COUNT):
        try:
            subprocess.run([settings.DNCONSOLE_PATH, "launch", "--index", str(i)], capture_output=True)
        except Exception as e:
            log_error(f"Error launching emulator {i}: {e}")

    log_info(f"Waiting up to 60s for all {settings.EMULATOR_COUNT} emulators to connect...")

    started = time.time()
    while time.time() - started < 60:
        all_dev = main_client.list_devices()

        if len(all_dev) >= settings.EMULATOR_COUNT:
            log_success("All emulators connected.")
            time.sleep(10)
            return True

        time.sleep(5)

    log_error("Timed out waiting for all emulators. Continuing with active devices.")
    return False


def get_compatible_devices(client):
    all_ids = client.list_devices()
    compatible = []

    for dev_id in all_ids:
        try:
            temp_client = UIAutomatorClient()
            if temp_client.connect(dev_id):
                result = temp_client.device.shell(f"pm list packages {settings.INSTAGRAM_PACKAGE}").output
                if settings.INSTAGRAM_PACKAGE in result:
                    compatible.append(dev_id)
        except Exception:
            pass

    return compatible


def device_task(device_id):
    client = UIAutomatorClient()
    if not client.connect(device_id):
        log_error(f"[{device_id}] Connection failed.")
        return False

    insta = InstagramService(client)
    log_info(f"[{device_id}] Starting...")

    if not insta.prepare_app():
        log_error(f"[{device_id}] App preparation failed.")
        return False

    return insta.run_flow()


def create_account():
    configure_logger("main", settings.LOG_FILE, settings.LOG_LEVEL)
    log_info("--- MULTI-DEVICE MODE ---")

    main_client = UIAutomatorClient()

    total_created = 0
    batches = 0

    while True:
        batches += 1

        devices = get_compatible_devices(main_client)

        if not devices:
            log_error("No device with Instagram found. Waiting 10s...")
            time.sleep(10)
            continue

        print("")
        log_info(f">>> BATCH #{batches} with {len(devices)} parallel devices")
        print("")

        with concurrent.futures.ThreadPoolExecutor(max_workers=len(devices)) as executor:
            futures = {executor.submit(device_task, d_id): d_id for d_id in devices}

            for fut in concurrent.futures.as_completed(futures):
                d_id = futures[fut]
                try:
                    ok = fut.result()
                    if ok:
                        total_created += 1
                        log_success(f"[{d_id}] Account created.")
                except Exception as exc:
                    log_error(f"[{d_id}] Exception: {exc}")

        log_info(f"STATUS: Total created: {total_created} | Batches: {batches}")
