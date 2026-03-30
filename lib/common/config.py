import yaml
import os

def load_config(path:str ="config.yaml"):
    """Load configuration from a YAML file."""
    with open(path,'r' ) as f:
        config = yaml.safe_load(f)
        return config
config = load_config()
