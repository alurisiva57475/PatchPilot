import json
import yaml

def load_spec(raw_bytes):
    text=raw_bytes.decode('utf-8-sig')
    try: data=json.loads(text)
    except json.JSONDecodeError: data=yaml.safe_load(text)
    if not isinstance(data,dict): raise ValueError('The specification must contain a YAML or JSON object.')
    if 'openapi' not in data and 'swagger' not in data: raise ValueError("Missing 'openapi' or 'swagger' version field.")
    if not isinstance(data.get('paths',{}),dict): raise ValueError("'paths' must be an object.")
    return data
