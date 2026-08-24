"""Base repository"""

from typing import TypeVar, Generic, Type, Optional, List
from sqlalchemy.orm import Session
from app.database.base import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    def __init__(self, model: Type[ModelType], db: Session):
        self.model = model
        self.db = db
    
    def get(self, id: int) -> Optional[ModelType]:
        query = self.db.query(self.model).filter(self.model.id == id)
        if hasattr(self.model, 'is_deleted'):
            query = query.filter(self.model.is_deleted == False)
        return query.first()
    
    def get_all(self, skip: int = 0, limit: int = 100, filters: Optional[dict] = None) -> List[ModelType]:
        query = self.db.query(self.model)
        if hasattr(self.model, 'is_deleted'):
            query = query.filter(self.model.is_deleted == False)
        if filters:
            for key, value in filters.items():
                if hasattr(self.model, key):
                    query = query.filter(getattr(self.model, key) == value)
        return query.offset(skip).limit(limit).all()
    
    def count(self, filters: Optional[dict] = None) -> int:
        query = self.db.query(self.model)
        if hasattr(self.model, 'is_deleted'):
            query = query.filter(self.model.is_deleted == False)
        if filters:
            for key, value in filters.items():
                if hasattr(self.model, key):
                    query = query.filter(getattr(self.model, key) == value)
        return query.count()
    
    def create(self, obj: ModelType) -> ModelType:
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj
    
    def update(self, id: int, update_data: dict) -> Optional[ModelType]:
        obj = self.get(id)
        if not obj:
            return None
        for key, value in update_data.items():
            if hasattr(obj, key):
                setattr(obj, key, value)
        self.db.commit()
        self.db.refresh(obj)
        return obj
    
    def delete(self, id: int, soft: bool = True) -> bool:
        obj = self.get(id)
        if not obj:
            return False
        if soft and hasattr(obj, 'soft_delete'):
            obj.soft_delete()
            self.db.commit()
        else:
            self.db.delete(obj)
            self.db.commit()
        return True
