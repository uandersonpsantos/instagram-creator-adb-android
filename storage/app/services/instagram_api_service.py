import random
import string

from storage.app.utils.logger import log_info, log_error, log_success
from storage.app.services import instagram_web_api_service as ig_web


class InstagramApiService:
    def activate_totp(self, username, password, email_target=None, on_new_password=None):
        username = (username or "").strip()
        if not username or not password:
            return None

        def log_fn(msg):
            log_info(f"[API] {msg}")

        def get_email_code():
            print(f"[{username}] Email verification required.")
            raw = input("Enter the confirmation code from Instagram email: ").strip()
            return raw or None

        def get_password_reset_link(email_dest):
            print(f"[{username}] Paste the password reset link for {email_dest}:")
            raw = input().strip()
            return raw or None

        def generate_new_password():
            nova = "".join(random.choice(string.ascii_lowercase + string.digits) for _ in range(12))
            if callable(on_new_password):
                try:
                    on_new_password(nova)
                except Exception:
                    pass
            return nova

        log_info(f"[API] Starting 2FA activation for @{username}...")

        try:
            key = ig_web.build_via_api(
                username,
                password,
                email_code=None,
                apply_photo_bio=True,
                get_email_code_fn=get_email_code,
                log_fn=log_fn,
                reset_email=email_target,
                get_password_reset_link_fn=get_password_reset_link,
                generate_new_password_fn=generate_new_password,
            )
        except Exception as e:
            log_error(f"[API] Error activating 2FA for @{username}: {e}")
            return None

        if key:
            log_success(f"[API] 2FA enabled for @{username}.")
            return key

        log_error(f"[API] Failed to enable 2FA for @{username}.")
        return None
