from sqlalchemy.orm import Session
from typing import Optional, List
from .models import Employee
from .schemas import EmployeeCreate, EmployeeUpdate

# Get employee by email
def get_employee_by_email(db: Session, email: str):
    return db.query(Employee).filter(Employee.email == email).first()

# Get employee by ID
def get_employee(db: Session, employee_id: int):
    return db.query(Employee).filter(Employee.id == employee_id).first()

# Get all employees with filters
def get_employees(
    db: Session, 
    skip: int = 0, 
    limit: int = 100,
    search: Optional[str] = None,
    department: Optional[str] = None
):
    query = db.query(Employee)
    
    if search:
        query = query.filter(
            (Employee.name.contains(search)) |
            (Employee.email.contains(search)) |
            (Employee.department.contains(search))
        )
    
    if department:
        query = query.filter(Employee.department == department)
    
    return query.offset(skip).limit(limit).all()

# Create new employee
def create_employee(db: Session, employee: EmployeeCreate):
    db_employee = Employee(**employee.dict())
    db.add(db_employee)
    db.commit()
    db.refresh(db_employee)
    return db_employee

# Update employee
def update_employee(db: Session, employee_id: int, employee: EmployeeUpdate):
    db_employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if db_employee is None:
        return None
    
    for key, value in employee.dict(exclude_unset=True).items():
        setattr(db_employee, key, value)
    
    db.commit()
    db.refresh(db_employee)
    return db_employee

# Delete employee
def delete_employee(db: Session, employee_id: int):
    db_employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if db_employee is None:
        return False
    
    db.delete(db_employee)
    db.commit()
    return True

# Bulk delete employees
def bulk_delete_employees(db: Session, employee_ids: List[int]):
    deleted_count = db.query(Employee).filter(Employee.id.in_(employee_ids)).delete(synchronize_session=False)
    db.commit()
    return deleted_count

# Get employee count
def get_employee_count(db: Session):
    return db.query(Employee).count()

# Get all departments
def get_all_departments(db: Session):
    departments = db.query(Employee.department).distinct().all()
    department_list = [dept[0] for dept in departments if dept[0]]
    
    if not department_list:
        department_list = ["Full Stack Development", "Automation Testing", "DevOps", 
                          "Cloud Technologies", "Cyber Security", "Gen AI"]
    
    return department_list