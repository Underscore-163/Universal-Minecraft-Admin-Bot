import requests
import yaml
import asyncio

with open("config.yml", 'r') as ymlfile:
    config = yaml.safe_load(ymlfile)["incus"]

async def get_vm_status():
    response=requests.get(f"https://{config["address"]}/1.0/instances/{config["vm_name"]}/state",
                          cert=(config["cert"],config["key"]),
                          verify=False
                          )
    if response.status_code == 200:
        status=response.json()["metadata"]["status"]
        return status
    else:
        return "Failed to connect to server"

async def start_vm():
    data={
            "action": "start",
            "force": False,
            "stateful": False,
            "timeout": 30
    }
    params={"project": config["project"]}
    print(params)
    print(data)
    response = requests.put(f"https://{config["address"]}/1.0/instances/{config["vm_name"]}/state",
                            cert=(config["cert"], config["key"]),
                            verify=False,
                            params=params,
                            json=data
                            )
    print(response.content)
    return response.status_code

print(asyncio.run(start_vm()))