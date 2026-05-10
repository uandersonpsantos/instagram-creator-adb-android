import sys
from storage.app.services.account_service import create_account

if __name__ == "__main__":
    try:
        create_account()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user.")
        print("Shutting down...")
        sys.exit(0)
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        sys.exit(1)
