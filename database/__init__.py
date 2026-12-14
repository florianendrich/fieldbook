from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from config import config


class DatabaseController:
    def __init__(self):
        self.engine = create_engine(config.DATABASE_URL)
        self.session = sessionmaker(bind=self.engine)()


database_controller = DatabaseController()
