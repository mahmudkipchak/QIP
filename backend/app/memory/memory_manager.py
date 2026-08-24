from sqlalchemy.orm import Session

from backend.app.memory.database import SessionLocal
from backend.app.models.memory_model import MemoryRecord

from backend.app.memory.short_term import short_term_memory
from backend.app.memory.long_term import long_term_memory
from backend.app.memory.semantic_memory import semantic_memory
from backend.app.memory.conversation_memory import conversation_memory
from backend.app.memory.procedural_memory import procedural_memory
from backend.app.memory.capability_memory import capability_memory
from backend.app.memory.development_history import development_history
from backend.app.memory.world_research_memory import world_research_memory


class MemoryManager:
    """
    Central manager for all memory types.
    """

    def __init__(self):
        self.short_term = short_term_memory
        self.long_term = long_term_memory
        self.semantic = semantic_memory
        self.conversation = conversation_memory
        self.procedural = procedural_memory
        self.capabilities = capability_memory
        self.development_history = development_history
        self.world_research = world_research_memory

    def remember(self, key: str, value: str):
        db: Session = SessionLocal()
        try:
            record = db.query(MemoryRecord).filter(
                MemoryRecord.key == key
            ).first()
            if record:
                record.value = value
            else:
                record = MemoryRecord(
                    key=key,
                    value=value,
                )
                db.add(record)
            db.commit()
        finally:
            db.close()

    def recall(self, key: str):
        db: Session = SessionLocal()
        try:
            record = db.query(MemoryRecord).filter(
                MemoryRecord.key == key
            ).first()
            return record.value if record else None
        finally:
            db.close()
    def delete(self, key: str):
        db: Session = SessionLocal()
        try:
            record = db.query(MemoryRecord).filter(
                MemoryRecord.key == key
            ).first()

            if record is None:
                return False

            db.delete(record)
            db.commit()
            return True
        finally:
            db.close()
    def create_skill(self, *args, **kwargs):
        return self.procedural.create_skill(*args, **kwargs)

    def get_skill(self, *args, **kwargs):
        return self.procedural.get_skill(*args, **kwargs)

    def list_skills(self, *args, **kwargs):
        return self.procedural.list_skills(*args, **kwargs)

    def delete_skill(self, *args, **kwargs):
        return self.procedural.delete_skill(*args, **kwargs)

    def create_procedure(self, *args, **kwargs):
        return self.procedural.create_procedure(*args, **kwargs)

    def get_procedure(self, *args, **kwargs):
        return self.procedural.get_procedure(*args, **kwargs)

    def list_procedures(self, *args, **kwargs):
        return self.procedural.list_procedures(*args, **kwargs)

    def add_procedure_step(self, *args, **kwargs):
        return self.procedural.add_step(*args, **kwargs)

    def get_procedure_steps(self, *args, **kwargs):
        return self.procedural.get_steps(*args, **kwargs)

    def delete_procedure(self, *args, **kwargs):
        return self.procedural.delete_procedure(*args, **kwargs)
    def record_development(
        self,
        *args,
        **kwargs,
    ):
        return self.development_history.record(
            *args,
            **kwargs,
        )

    def get_development_event(
        self,
        *args,
        **kwargs,
    ):
        return self.development_history.get(
            *args,
            **kwargs,
        )

    def list_development_history(
        self,
        *args,
        **kwargs,
    ):
        return self.development_history.list(
            *args,
            **kwargs,
        )

    def delete_development_event(
        self,
        *args,
        **kwargs,
    ):
        return self.development_history.delete(
            *args,
            **kwargs,
        )
    def create_world_research(self, *args, **kwargs):
        return self.world_research.create(*args, **kwargs)

    def get_world_research(self, *args, **kwargs):
        return self.world_research.get(*args, **kwargs)

    def list_world_research(self, *args, **kwargs):
        return self.world_research.list(*args, **kwargs)

    def delete_world_research(self, *args, **kwargs):
        return self.world_research.delete(*args, **kwargs)

    def create_capability(self, *args, **kwargs):
        return self.capabilities.create(*args, **kwargs)

    def get_capability(self, *args, **kwargs):
        return self.capabilities.get(*args, **kwargs)

    def get_capability_by_name(self, *args, **kwargs):
        return self.capabilities.get_by_name(*args, **kwargs)

    def list_capabilities(self, *args, **kwargs):
        return self.capabilities.list(*args, **kwargs)

    def update_capability(self, *args, **kwargs):
        return self.capabilities.update(*args, **kwargs)

    def delete_capability(self, *args, **kwargs):
        return self.capabilities.delete(*args, **kwargs)
    def save_short(self, key, value):
        self.short_term.save(key, value)

    def load_short(self, key):
        return self.short_term.load(key)

    def save_long(self, key, value):
        self.long_term.save(key, value)

    def load_long(self, key):
        return self.long_term.load(key)

    def save_semantic(self, key, value):
        self.semantic.save(key, value)

    def load_semantic(self, key):
        return self.semantic.load(key)

    def add_message(self, conversation_id, message):
        self.conversation.save(
            conversation_id,
            message,
        )

    def get_messages(self, conversation_id):
        return self.conversation.load(
            conversation_id,
        )


memory_manager = MemoryManager()






