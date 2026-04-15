from backend.db.database import engine
from backend.models.user import User
from backend.models.chat import Chat

User.metadata.create_all(bind=engine)
Chat.metadata.create_all(bind=engine)