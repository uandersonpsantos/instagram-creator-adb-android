import time
import random
import threading
from faker import Faker
from unidecode import unidecode
from pathlib import Path
from storage.app.utils.logger import log_info, log_success, log_error, log_warning
from storage.config.settings import get_settings
from storage.app.services.instagram_api_service import InstagramApiService

settings = get_settings()


class InstagramService:
    _save_lock = threading.Lock()

    def __init__(self, client):
        self.client = client
        self.device = client.device
        self.device_id = str(client.device.serial)
        self.package = settings.INSTAGRAM_PACKAGE
        self.faker = Faker("pt_BR")
        seed = int(time.time() * 1000) + hash(self.device_id)
        self.faker.seed_instance(seed)
        self.rng = random.Random(seed)
        self.invalid_codes = set()
        self.full_name = ""
        self.first_clean = ""
        self.last_clean = ""
        self.email = ""
        self.password = ""
        self.username = ""
        self._generate_identity()

        self.steps_done = {
            "initial_screen": False,
            "email_option": False,
            "fill_email": False,
            "enter_code": False,
            "create_password": False,
            "skip_date": False,
            "fill_age": False,
            "fill_name": False,
            "validate_username": False,
            "combined_data": False,
            "accept_terms": False,
        }

        self.triggers = {
            "initial_screen": "Criar nova conta",
            "email_option": "Qual é o número do seu celular?",
            "fill_email": "Qual é seu email?",
            "enter_code": "Insira o código de confirmação",
            "create_password": "Crie uma senha",
            "skip_date": "android:id/numberpicker_input",
            "fill_age": "Qual é sua idade?",
            "fill_name": "Qual é seu nome?",
            "validate_username": "Crie um nome de usuário",
            "combined_data": "Adicione seus dados",
        }

    def log(self, msg, kind="info"):
        message = f"[{self.device_id}] {msg}"
        if kind == "success":
            log_success(message)
        elif kind == "error":
            log_error(message)
        elif kind == "warning":
            log_warning(message)
        else:
            log_info(message)

    def _generate_identity(self):
        try:
            first = self.faker.first_name_female()
            last = self.faker.last_name()
            self.full_name = f"{first} {last}"
            self.first_clean = unidecode(first.lower().replace(" ", ""))
            self.last_clean = unidecode(last.lower().replace(" ", ""))
        except Exception as e:
            self.log(f"Identity generation error: {e}", "error")

    def _prompt_email(self):
        self.log("Enter the email address to use for registration:")
        return input().strip()

    def _prompt_verification_code(self):
        self.log("Enter the confirmation code from your email:")
        return input().strip()

    def run_flow(self):
        try:
            self.log(f"Starting signup: {self.full_name}")

            global_start = time.time()
            last_restart = global_start

            while not self.steps_done["accept_terms"]:
                try:
                    if time.time() - global_start > settings.GLOBAL_FLOW_TIMEOUT:
                        self.log("GLOBAL TIMEOUT REACHED. Taking screenshot and aborting.", "error")
                        self._take_screenshot("timeout_global")
                        return False

                    if self.device(textContains="Ocorreu um erro").exists(timeout=0.1):
                        self.log("Blocked: generic error dialog. Aborting.", "error")
                        return False

                    if not self.steps_done["initial_screen"]:
                        for start_text in ["Criar nova conta", "Começar"]:
                            btn = self.device(text=start_text)
                            if btn.exists():
                                btn.click()
                                self.steps_done["initial_screen"] = True
                                break

                        if self.steps_done["initial_screen"]:
                            continue

                        if time.time() - last_restart > 25:
                            self.log("Initial screen not found in 25s. Restarting Instagram...", "warning")
                            self.device.app_stop(self.package)
                            time.sleep(1)
                            self.client.open_app(self.package)
                            last_restart = time.time()
                            continue

                    if not self.steps_done["email_option"]:
                        if self._handle_step("email_option", action="tap", target="Cadastrar-se com o email"):
                            self.steps_done["email_option"] = True
                            continue

                    if not self.steps_done["fill_email"]:
                        if self._wait_for_text(self.triggers["fill_email"]):
                            self.email = self._prompt_email()
                            if not self.email:
                                self.log("Email is required.", "error")
                                return False
                            if self._fill_field_and_next(self.email):
                                if self.device(textContains="We restrict certain activity").exists(timeout=5):
                                    self.log("Blocked: restriction message. Aborting.", "error")
                                    return False
                                self.steps_done["fill_email"] = True
                                continue

                    if not self.steps_done["enter_code"]:
                        if self._wait_for_text(self.triggers["enter_code"]):
                            code = self._prompt_verification_code()
                            if not code:
                                return False
                            if self._enter_code(code):
                                if self.device(textContains="Please wait a few minutes").exists(timeout=5):
                                    self.log("Blocked: rate limit message. Aborting.", "error")
                                    return False
                                self.steps_done["enter_code"] = True
                                continue
                            self.invalid_codes.add(code)
                            self._resend_code()

                    if not self.steps_done["create_password"]:
                        if self._wait_for_text(self.triggers["create_password"]):
                            self.password = self.faker.password()
                            self.log(f"Password: {self.password}")
                            if self._fill_field_and_next(self.password):
                                self.steps_done["create_password"] = True
                                continue

                    if not self.steps_done["skip_date"]:
                        if self.device(resourceId=self.triggers["skip_date"]).exists(timeout=0.1):
                            self.device(text="CANCELAR").click_exists(timeout=2)
                            self._tap_next(times=2)
                            self.steps_done["skip_date"] = True
                            continue

                    if not self.steps_done["fill_age"]:
                        if self._wait_for_text(self.triggers["fill_age"]):
                            age = str(self.rng.randint(20, 42))
                            if self._fill_field_and_next(age):
                                self.device(text="OK").click_exists(timeout=2)
                                self.steps_done["fill_age"] = True
                                continue

                    if not self.steps_done["combined_data"]:
                        if self._wait_for_text("Edite como você aparecerá") or self._wait_for_text(
                            self.triggers["combined_data"]
                        ):
                            if self._handle_combined_profile():
                                self.steps_done["combined_data"] = True
                                self.steps_done["fill_name"] = True
                                self.steps_done["validate_username"] = True
                                continue

                        if not self.steps_done["fill_name"] and self._wait_for_text(self.triggers["fill_name"]):
                            if self._fill_field_and_next(self.full_name):
                                self.steps_done["fill_name"] = True
                                continue

                        if not self.steps_done["validate_username"] and self._wait_for_text(
                            self.triggers["validate_username"]
                        ):
                            field = self.device(className="android.widget.EditText")
                            if self._try_set_username(field):
                                self.device(text="Avançar").click()
                                self.steps_done["validate_username"] = True
                                continue
                            else:
                                self.log("Failed to set custom username.", "error")
                                return False

                    if not self.steps_done["accept_terms"]:
                        agree = self.device(text="Concordo")
                        if agree.exists(timeout=0.1):
                            agree.click()
                            self.steps_done["accept_terms"] = True
                            self.log("Terms accepted.", "success")

                except Exception as inner_e:
                    self.log(f"Step loop error: {inner_e}", "error")
                    time.sleep(1)

            return self.validate_profile(enable_two_factor=True)

        except Exception as e:
            self.log(f"Catastrophic flow failure: {e}", "error")
            return False

    def _handle_combined_profile(self):
        try:
            name_field = self.device(className="android.widget.EditText", instance=0)
            if not name_field.exists(timeout=5):
                return False
            name_field.set_text(self.full_name)
            self.log("Name filled. Waiting 3s before username...")
            time.sleep(3)

            user_field = self.device(className="android.widget.EditText", instance=1)
            if not user_field.exists(timeout=10):
                self.log("Username field not found on combined screen.", "error")
                return False

            if not self._try_set_username(user_field):
                self.log("Could not set a valid username from templates.", "error")
                return False

            self.device(text="Avançar").click()
            return True
        except Exception as e:
            self.log(f"Combined profile error: {e}", "error")
            return False

    def validate_profile(self, enable_two_factor=True):
        try:
            self.log("Validating profile (timeout: 60s)...")
            start = time.time()

            while time.time() - start < 60:
                try:
                    if self.device(textContains="Confirme que você é humano").exists(timeout=0.1):
                        self.log("Checkpoint detected. Closing app...", "error")
                        self.device.app_stop(self.package)
                        return False

                    if self.device(textContains="RELATAR PROBLEMA").exists(timeout=0.1):
                        self.log("Creation failed: report problem screen.", "error")
                        self.device.app_stop(self.package)
                        return False

                    if self.device(resourceId="com.instagram.android:id/tab_avatar").exists(timeout=1):
                        self.log("Home detected", "success")
                        if enable_two_factor:
                            secret = self.enable_two_factor_api()
                            if secret:
                                self._save_account(secret)
                                return True
                            self.log("Could not enable 2FA. Account not saved.", "error")
                            return False
                        return True

                    for txt in ["Pular", "Agora não", "Entendi", "Não, pular"]:
                        btn = self.device(text=txt)
                        if btn.exists():
                            try:
                                btn.click()
                            except Exception:
                                pass

                    time.sleep(1)
                except Exception:
                    time.sleep(0.5)

            return False
        except Exception as e:
            self.log(f"Validation fatal error: {e}", "error")
            return False

    def enable_two_factor_api(self):
        self.log("Starting 2FA activation via API...")
        try:
            svc = InstagramApiService()

            def on_password_reset(new_pw):
                if new_pw:
                    self.password = str(new_pw)
                    self.log("Password updated via web reset.", "warning")

            key = svc.activate_totp(
                self.username,
                self.password,
                email_target=self.email,
                on_new_password=on_password_reset,
            )
            if key:
                self.log("2FA enabled via API.", "success")
                return key
            return None
        except Exception as e:
            self.log(f"2FA API error: {e}", "error")
            return None

    def _username_candidates(self):
        first = self.first_clean
        last = self.last_clean
        out = []

        for _ in range(3):
            n2 = str(random.randint(10, 99))
            n1 = str(random.randint(1, 9))

            if len(first) > 0:
                out.append(f"{first[0]}.{n2}{last}")

            out.append(f"{first}{n2}{last}")

            if len(first) >= 3:
                out.append(f"{first[:3]}.{n1}{last}")

            out.append(f"{first}.{last}{n2}")

            if len(first) >= 2:
                out.append(f"{first[:2]}{n2}{last}")

        suffixes = ["", "71", ".ofc", ".top", "123", "01", ".fc", ".br", ".oficial", ".real"]
        base = f"{first}{last}"
        for suf in suffixes:
            out.append(f"{base}{suf}")

        return out

    def _maybe_leet(self, name):
        if sum(c.isdigit() for c in name) >= 3:
            return name

        mapping = {"a": "4", "e": "3", "i": "1", "o": "0", "s": "5"}
        candidates = [i for i, ch in enumerate(name) if ch in mapping]
        if not candidates:
            return name
        idx = random.choice(candidates)
        ch = name[idx]
        return name[:idx] + mapping[ch] + name[idx + 1 :]

    def _try_set_username(self, user_field):
        bases = self._username_candidates()
        random.shuffle(bases)

        if not bases:
            self.log("No username candidates. Using suggestion...", "warning")
            suggested = user_field.get_text()
            if suggested and len(suggested) > 3:
                self.username = suggested.strip()
                return True
            bases = ["user.123", "user.top"]

        for base in bases:
            candidate = self._maybe_leet(base)
            self.log(f"Trying username: {candidate}")

            user_field.set_text(candidate)
            time.sleep(3)

            if self.device(textContains="não está disponível").exists(timeout=1):
                self.log(f"Username {candidate} unavailable. Next...", "warning")
                continue

            self.username = candidate
            self.log(f"Username {self.username} accepted.", "success")
            return True

        return False

    def _save_account(self, secret):
        try:
            with InstagramService._save_lock:
                self.log(f"Saving account: {self.username}", "success")
                with open("contas.txt", "a", encoding="utf-8") as f:
                    f.write(f"{secret}\n{self.username}\n{self.password}\n")
        except Exception as e:
            self.log(f"Save error: {e}", "error")

    def _wait_for_text(self, text, timeout=0.1):
        try:
            return self.device(textContains=text).exists(timeout=timeout)
        except Exception:
            return False

    def _fill_field_and_next(self, text):
        try:
            field = self.device(className="android.widget.EditText")
            if field.exists(timeout=5):
                field.set_text(text)
                time.sleep(0.5)
                self.device(text="Avançar").click_exists(timeout=5)
                return True
            return False
        except Exception:
            return False

    def _enter_code(self, code):
        try:
            self.device.send_keys(code)
            time.sleep(1.5)
            return not self.device(textContains="inválido").exists(timeout=1)
        except Exception:
            return False

    def _resend_code(self):
        try:
            self.device(text="Não recebi o código").click_exists(timeout=5)
            time.sleep(1)
            btn = self.device(text="Reenviar código de confirmação")
            if btn.exists(timeout=5):
                btn.click()
        except Exception:
            pass

    def _tap_next(self, times=1):
        try:
            for _ in range(times):
                self.device(text="Avançar").click_exists(timeout=5)
                time.sleep(0.5)
        except Exception:
            pass

    def _handle_step(self, step_name, action="tap", target=None):
        try:
            if self.device(text=self.triggers[step_name]).exists():
                if action == "tap" and target:
                    time.sleep(random.uniform(1, 2))
                    self.device(text=target).click_exists(timeout=2)
                    return True
            return False
        except Exception:
            return False

    def _take_screenshot(self, reason):
        try:
            folder = Path("storage/screenshots")
            folder.mkdir(parents=True, exist_ok=True)
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            filename = f"{self.device_id}_{reason}_{timestamp}.png"
            path = folder / filename
            self.device.screenshot(str(path))
            self.log(f"Screenshot saved: {filename}")
        except Exception as e:
            self.log(f"Screenshot error: {e}", "error")

    def prepare_app(self):
        try:
            self.client.clear_app_data(self.package)
            self.client.grant_permissions(self.package)
            return self.client.open_app(self.package)
        except Exception:
            return False
