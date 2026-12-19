import sys,platform,shutil,importlib.util,json
print(json.dumps({"python":sys.version,"os":platform.platform(),"arch":platform.machine(),
"modules":{x:bool(importlib.util.find_spec(x)) for x in ["fastapi","sqlalchemy","boto3","uvicorn","httpx","psycopg"]},
"commands":{x:shutil.which(x) for x in ["postgres","psql","docker","node"]}},indent=2))
