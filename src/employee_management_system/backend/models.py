from sqlalchemy import Column, Integer, String, Float
from .database_setup import Base

class Employee(Base):
    __tablename__ = "employees"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    phone = Column(String)
    department = Column(String, index=True)
    position = Column(String)
    salary = Column(Float)
    address = Column(String)