
from pathlib import Path
from dotenv import dotenv_values

env_path = Path("backend/.env")
if env_path.exists():
    config = dotenv_values(env_path)
    print(f"Keys in {env_path}:")
    for key in config.keys():
        print(key)
else:
    print(f"{env_path} does not exist.")
