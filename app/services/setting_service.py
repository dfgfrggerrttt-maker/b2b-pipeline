"""Setting service"""

from sqlalchemy.orm import Session
from typing import List, Any, Optional

from app.models.setting import Setting
from app.core.exceptions import NotFoundException, BadRequestException
from app.core.logging import get_logger

logger = get_logger(__name__)


class SettingService:
    def __init__(self, db: Session):
        self.db = db
    
    def get_setting(self, key: str) -> Setting:
        setting = self.db.query(Setting).filter(Setting.key == key).first()
        if not setting:
            raise NotFoundException("Setting", key)
        return setting
    
    def list_settings(
        self, category: Optional[str] = None, include_private: bool = False
    ) -> List[Setting]:
        query = self.db.query(Setting)
        if category:
            query = query.filter(Setting.category == category)
        if not include_private:
            query = query.filter(Setting.is_public == True)
        return query.order_by(Setting.category, Setting.key).all()
    
    def update_setting(self, key: str, value: Any) -> Setting:
        setting = self.get_setting(key)
        if not setting.is_editable:
            raise BadRequestException(f"Setting '{key}' is not editable")
        if isinstance(value, bool):
            setting.value_type = "bool"
            setting.value = "true" if value else "false"
        elif isinstance(value, (dict, list)):
            import json
            setting.value_type = "json"
            setting.value = json.dumps(value)
        elif isinstance(value, int):
            setting.value_type = "int"
            setting.value = str(value)
        else:
            setting.value_type = "string"
            setting.value = str(value)
        self.db.commit()
        self.db.refresh(setting)
        return setting
    
    def initialize_default_settings(self):
        defaults = [
            {"key": "app.name", "value": "Autonomous B2B Sales Pipeline", "value_type": "string", "category": "general", "is_public": True, "is_editable": True},
            {"key": "app.language", "value": "ar", "value_type": "string", "category": "general", "is_public": True, "is_editable": True},
        ]
        for setting_data in defaults:
            existing = self.db.query(Setting).filter(Setting.key == setting_data["key"]).first()
            if not existing:
                setting = Setting(**setting_data)
                self.db.add(setting)
        self.db.commit()
        logger.info("Default settings initialized")
