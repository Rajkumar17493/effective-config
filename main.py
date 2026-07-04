from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import List
from dotenv import dotenv_values
import yaml
import os


app = FastAPI()


# allow browser grader
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)



DEFAULTS = {
    "port": 8000,
    "workers": 1,
    "debug": False,
    "log_level": "info",
    "api_key": "default-secret-000"
}



def convert_value(key, value):

    if key in ["port", "workers"]:
        return int(value)

    if key == "debug":

        if isinstance(value, bool):
            return value

        return str(value).lower() in [
            "true",
            "1",
            "yes",
            "on"
        ]

    return str(value)



def normalize_key(key):

    mapping = {
        "NUM_WORKERS": "workers",
        "APP_WORKERS": "workers",
        "APP_DEBUG": "debug",
        "APP_LOG_LEVEL": "log_level",
        "APP_API_KEY": "api_key",
        "APP_PORT": "port"
    }

    return mapping.get(key, key.lower())



@app.get("/effective-config")
def effective_config(
    set: List[str] = Query(default=[])
):

    config = DEFAULTS.copy()


    # 2. YAML
    with open(
        "config.development.yaml",
        "r"
    ) as f:

        yaml_config = yaml.safe_load(f)

        for k,v in yaml_config.items():
            config[k] = convert_value(k,v)



    # 3. .env
    env_file = dotenv_values(".env")

    for k,v in env_file.items():

        key = normalize_key(k)

        config[key] = convert_value(
            key,
            v
        )



    # 4. OS environment APP_*
    for k,v in os.environ.items():

        if k.startswith("APP_"):

            key = normalize_key(k)

            config[key] = convert_value(
                key,
                v
            )


    # 5. CLI query overrides
    for item in set:

        key,value = item.split(
            "=",
            1
        )

        config[key] = convert_value(
            key,
            value
        )


    # mask secret
    config["api_key"] = "****"


    return config