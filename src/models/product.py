import datetime
from typing import Dict, Any

from beanie import Document


class Product(Document):
    fields: Dict[str, Any]
    
    class Settings:
        use_state_management = True
        use_revision = True
