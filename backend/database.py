import os 
from dotenv import load_dotenv 
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession 
from sqlalchemy.orm import sessionmaker, DeclarativeBase 

load_dotenv() 

# Comment this out so it stops reading the broken .env file:
DATABASE_URL = os.getenv("DATABASE_URL") 

engine = create_async_engine(DATABASE_URL) 
async_session_maker = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False) 

class Base(DeclarativeBase): 
    pass 

async def get_async_session(): 
    async with async_session_maker() as session: 
        yield session
