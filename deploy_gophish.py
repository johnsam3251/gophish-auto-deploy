import subprocess
import requests
import json
import os
import logging
from config import *

logging.basicConfig(filename="deploy.log", level=logging.INFO)

def run(cmd):
    print(f"Running: {cmd}")
    logging.info(cmd)
    subprocess.run(cmd, shell=True, check=True)

# STEP 1 - Update system
def prepare():
    run("sudo apt update")
    run("sudo apt upgrade -y")
    run("sudo apt install unzip certbot -y")

# STEP 2 - Get latest GoPhish
def get_gophish():
    url = "https://api.github.com/repos/gophish/gophish/releases/latest"
    data = requests.get(url).json()

    for asset in data["assets"]:
        if "linux-64bit.zip" in asset["name"]:
            return asset["browser_download_url"]

# STEP 3 - Install GoPhish
def install(url):
    run("mkdir -p /opt/gophish")
    os.chdir("/opt/gophish")
    run(f"wget {url} -O gophish.zip")
    run("unzip gophish.zip")

# STEP 4 - Configure
def configure():
    path = "/opt/gophish/config.json"

    with open(path) as f:
        config = json.load(f)

    config["admin_server"]["listen_url"] = "0.0.0.0:3333"

    config["admin_server"]["cert_path"] = f"/etc/letsencrypt/live/{SUBDOMAIN}.{DOMAIN}/fullchain.pem"
    config["admin_server"]["key_path"] = f"/etc/letsencrypt/live/{SUBDOMAIN}.{DOMAIN}/privkey.pem"

    with open(path, "w") as f:
        json.dump(config, f, indent=4)

# STEP 5 - SSL Certificate
def ssl():
    run(f"sudo certbot certonly --standalone -d {SUBDOMAIN}.{DOMAIN} --agree-tos --email {EMAIL} --non-interactive")

# STEP 6 - Start GoPhish
def start():
    os.chdir("/opt/gophish")

    log_file = open("gophish_output.txt", "w")

    process = subprocess.Popen(
        ["./gophish"],
        stdout=log_file,
        stderr=log_file
    )

    print("GoPhish started!")

# MAIN
def main():
    print("Starting deployment...")

    prepare()

    url = get_gophish()

    install(url)

    configure()

    ssl()

    start()

    print("Done! Check logs.")

if __name__ == "__main__":
    main()