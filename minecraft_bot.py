import asyncio

import yaml
import requests

with open("config.yml", 'r') as ymlfile:
    config = yaml.safe_load(ymlfile)["minecraft"]

async def add_to_whitelist(username):
    print(f"Adding {username} to whitelist")
    for server in config["server_ids"]:
        response=requests.post(f"https://{config["address"]}/api/v2/servers/{server}/stdin",
                               data=f"whitelist add {username}",
                               headers={"Authorization": f"Bearer {config['api_token']}"},
                               verify=False)
        await asyncio.sleep(2)
        print(response.json())

async def remove_from_whitelist(username):
    print(f"Removing {username} from whitelist")
    for server in config["server_ids"]:
        response = requests.post(f"https://{config["address"]}/api/v2/servers/{server}/stdin",
                                 data=f"whitelist remove {username}",
                                 headers={"Authorization": f"Bearer {config['api_token']}"},
                                 verify=False)
        await asyncio.sleep(2)
        print(response.json())



async def get_crafty_status():
    try:
        response = requests.get(f"https://{config["address"]}/api/v2/crafty/check",
                                 headers={"Authorization": f"Bearer {config['api_token']}"},
                                 verify=False)
        if response.status_code != 200:
            raise Exception
        else:
            return "Working"
    except:
        return "Could not connect to Crafty"


if __name__ == "__main__":
    asyncio.run(add_to_whitelist("StrangeRav3n"))
    asyncio.run(remove_from_whitelist("StrangeRav3n"))
