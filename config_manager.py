# config_manager.py (Version 2.0 - Robust & Bulletproof)

import json
import os # We need the 'os' module to build absolute paths

# --- This is the key change ---
# It builds a full, absolute path to 'config.json' based on the location
# of this config_manager.py file. This makes it independent of where
# you run the main script from.
SCRIPT_DIRECTORY = os.path.dirname(os.path.abspath(__file__))
CONFIG_FILE_PATH = os.path.join(SCRIPT_DIRECTORY, 'config.json')

def load_config():
    """Loads the configuration from the absolute file path."""
    try:
        with open(CONFIG_FILE_PATH, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"CRITICAL ERROR: config.json not found at {CONFIG_FILE_PATH}")
        # Return an empty dict to avoid crashing the bot on startup
        return {}
    except json.JSONDecodeError:
        print(f"CRITICAL ERROR: config.json at {CONFIG_FILE_PATH} is not valid JSON.")
        return {}


def save_config(config_data):
    """Saves the configuration to the absolute file path."""
    try:
        with open(CONFIG_FILE_PATH, 'w') as f:
            # Write the new data
            json.dump(config_data, f, indent=2)
            
            # These lines force the operating system to write the changes
            # from memory to the actual disk immediately.
            f.flush()
            os.fsync(f.fileno())

        # This print statement is our new diagnostic tool.
        print(f"[Info] Configuration successfully saved to: {CONFIG_FILE_PATH}")

    except Exception as e:
        # If saving fails for any reason, we will now see a clear error.
        print(f"❌ CRITICAL ERROR: Could not save config.json! Error: {e}")