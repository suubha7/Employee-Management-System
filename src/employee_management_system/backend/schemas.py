from pydantic import BaseModel, EmailStr
from typing import Optional

class EmployeeCreate(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None
    department: str
    position: Optional[str] = None
    salary: Optional[float] = 0.0
    address: Optional[str] = None

class EmployeeUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    department: Optional[str] = None
    position: Optional[str] = None
    salary: Optional[float] = None
    address: Optional[str] = None

class EmployeeResponse(BaseModel):
    id: int
    name: str
    email: str
    phone: Optional[str]
    department: str
    position: Optional[str]
    salary: Optional[float]
    address: Optional[str]
    
    class Config:
        from_attributes = True