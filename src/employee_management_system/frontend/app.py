import streamlit as st
import requests
import pandas as pd

# API Configuration
API_URL = "http://localhost:8000"

# Page Configuration
st.set_page_config(
    page_title="Employee Management System",
    page_icon="👥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        padding: 0rem 1rem;
    }
    .stButton>button {
        width: 100%;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'page' not in st.session_state:
    st.session_state.page = 'login'

# API Functions
def get_employees(search=None, department=None):
    try:
        params = {}
        if search:
            params['search'] = search
        if department:
            params['department'] = department
        
        response = requests.get(f"{API_URL}/employees/", params=params, timeout=5)
        if response.status_code == 200:
            return response.json()
        return []
    except Exception as e:
        st.error(f"Error: Cannot connect to backend. Make sure FastAPI is running on port 8000")
        return []

def create_employee(data):
    try:
        response = requests.post(f"{API_URL}/employees/", json=data, timeout=5)
        if response.status_code == 201:
            return True, response.json()
        else:
            return False, response.text
    except Exception as e:
        return False, f"Cannot connect to backend: {str(e)}"

def update_employee(employee_id, data):
    try:
        response = requests.put(f"{API_URL}/employees/{employee_id}", json=data, timeout=5)
        if response.status_code == 200:
            return True, response.json()
        else:
            return False, response.text
    except Exception as e:
        return False, str(e)

def delete_employee(employee_id):
    try:
        response = requests.delete(f"{API_URL}/employees/{employee_id}", timeout=5)
        return response.status_code == 200
    except Exception as e:
        st.error(f"Error deleting employee: {e}")
        return False

def bulk_delete_employees(employee_ids):
    try:
        response = requests.post(f"{API_URL}/employees/bulk-delete/", json=employee_ids, timeout=5)
        return response.status_code == 200
    except Exception as e:
        st.error(f"Error in bulk delete: {e}")
        return False

def get_departments():
    try:
        response = requests.get(f"{API_URL}/departments/", timeout=5)
        if response.status_code == 200:
            return response.json().get('departments', [])
        return ["Full Stack Development", "Automation Testing", "DevOps", 
                "Cloud Technologies", "Cyber Security", "Gen AI"]
    except:
        return ["Full Stack Development", "Automation Testing", "DevOps", 
                "Cloud Technologies", "Cyber Security", "Gen AI"]

def get_employee_count():
    try:
        response = requests.get(f"{API_URL}/employees/stats/count", timeout=5)
        if response.status_code == 200:
            return response.json().get('total_employees', 0)
        return 0
    except:
        return 0

# LOGIN PAGE
def login_page():
    st.markdown("<h1 style='text-align: center;'>JALA Academy</h1>", unsafe_allow_html=True)
    st.markdown("<h3 style='text-align: center;'>Employee Management System</h3>", unsafe_allow_html=True)
    st.markdown("<h5 style='text-align: center;'>Demo Credentials: Email: subha@demo.com  Password: demo123</h5>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        st.markdown("### Sign In")
        email = st.text_input("Email or Mobile No", placeholder="Enter your email")
        password = st.text_input("Password", type="password", placeholder="Enter password")
        remember_me = st.checkbox("Remember Me")
        
        if st.button("Sign In", type="primary"):
            if email == "subha@demo.com" and password == "demo123":
                st.session_state.logged_in = True
                st.session_state.page = 'home'
                st.rerun()
            else:
                st.error("Invalid credentials!")

# HOME PAGE 
def home_page():
    st.title("Welcome to JALA Academy")
    st.markdown("### Employee Management System")
    
    st.markdown("""
    **JALA Academy offers Job Guaranteed Programs for Freshers to 12 years' experience on:**
    - Full Stack Development
    - Automation Testing
    - DevOps
    - Cloud Technologies
    - Cyber Security
    - Gen AI
    
    Training would be completely on live Project scenarios.
    """)
    
    # Statistics
    col1, col2 = st.columns(2)
    
    total_employees = get_employee_count()
    
    with col1:
        st.metric("Total Employees", total_employees)
    with col2:
        st.metric("Departments", len(get_departments()))

# EMPLOYEE PAGE (CRUD) 
def employee_page():
    st.title("Employee Management")
    
    tab1, tab2, tab3 = st.tabs(["View Employees", "Add Employee", "Search & Filter"])
    
    # TAB 1: View Employees
    with tab1:
        st.subheader("All Employees")
        
        employees = get_employees()
        
        if employees:
            df = pd.DataFrame(employees)
            
            # Check which columns exist
            display_cols = []
            for col in ['id', 'name', 'email', 'phone', 'department', 'position', 'salary']:
                if col in df.columns:
                    display_cols.append(col)
            
            st.dataframe(
                df[display_cols],
                use_container_width=True,
                hide_index=True
            )
            
            st.markdown("---")
            
            col1, col2 = st.columns(2)
            
            with col1:
                employee_id = st.number_input("Employee ID", min_value=1, step=1, key="delete_id")
            
            with col2:
                if st.button("Delete Employee", type="secondary"):
                    if delete_employee(employee_id):
                        st.success("Employee deleted successfully!")
                        st.rerun()
                    else:
                        st.error("Failed to delete employee!")
        else:
            st.info("No employees found. Add your first employee!")
    
    # TAB 2: Add Employee
    with tab2:
        st.subheader("Add New Employee")
        
        with st.form("add_employee_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("Full Name *", placeholder="Enter full name")
                email = st.text_input("Email *", placeholder="email@example.com")
                phone = st.text_input("Phone", placeholder="+91-XXXXXXXXXX")
                department = st.selectbox(
                    "Department *",
                    get_departments()
                )
                position = st.text_input("Position", placeholder="e.g., Senior Developer")
            
            with col2:
                salary = st.number_input("Salary", min_value=0.0, step=10000.0, value=500000.0)
                address = st.text_area("Address", placeholder="Enter full address")
            
            submitted = st.form_submit_button("Add Employee", type="primary")
            
            if submitted:
                if name and email and department:
                    employee_data = {
                        "name": name,
                        "email": email,
                        "phone": phone,
                        "department": department,
                        "position": position,
                        "salary": salary,
                        "address": address
                    }
                    
                    success, response = create_employee(employee_data)
                    
                    if success:
                        st.success("Employee added successfully!")
                        st.balloons()
                        st.rerun()
                    else:
                        st.error(f"Failed to add employee: {response}")
                else:
                    st.warning("Please fill all required fields (marked with *)")
    
    # TAB 3: Search & Filter
    with tab3:
        st.subheader("Search & Filter Employees")
        
        col1, col2 = st.columns(2)
        
        with col1:
            search_term = st.text_input("Search", placeholder="Name, email, department...")
        
        with col2:
            departments = ["All"] + get_departments()
            department_filter = st.selectbox("Filter by Department", departments)
        
        # Auto search when inputs change or show all initially
        dept = None if department_filter == "All" else department_filter
        
        employees = get_employees(search=search_term if search_term else None, department=dept)
        
        if employees:
            df = pd.DataFrame(employees)
            display_cols = []
            for col in ['id', 'name', 'email', 'department', 'position', 'salary']:
                if col in df.columns:
                    display_cols.append(col)
            
            st.dataframe(
                df[display_cols],
                use_container_width=True,
                hide_index=True
            )
            st.success(f"Found {len(employees)} employees")
        else:
            st.warning("No employees found. Please add employees first using the 'Add Employee' tab.")

# MORE MENU 
def more_menu():
    st.title("More Options")

    st.subheader("Bulk Operations")
    bulk_ids = st.text_input("Enter Employee IDs (comma-separated)", placeholder="e.g., 1,2,3")
    
    if st.button("Delete Selected Employees", type="secondary"):
        if bulk_ids:
            try:
                ids = [int(id.strip()) for id in bulk_ids.split(',')]
                if bulk_delete_employees(ids):
                    st.success(f"Deleted {len(ids)} employees!")
                    st.rerun()
                else:
                    st.error("Bulk delete failed!")
            except:
                st.error("Invalid ID format!")
        else:
            st.warning("Please enter employee IDs")

# SETTINGS PAGE 
def settings_page():
    st.title("Settings")
    
    st.subheader("Application Settings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.text_input("Application Name", value="Employee Management System")
        st.text_input("Organization", value="JALA Academy")
        st.selectbox("Theme", ["Light", "Dark"])
    
    with col2:
        st.number_input("Records per page", min_value=10, max_value=100, value=50)
        st.selectbox("Currency", ["INR", "USD", "EUR"])
    
    if st.button("Save Settings"):
        st.success("Settings saved successfully!")

# MAIN APP
def main():
    if not st.session_state.logged_in:
        login_page()
    else:
        # Sidebar Navigation
        with st.sidebar:
            st.markdown("### Guest User")
            st.markdown("**Role:** User")
            st.markdown("---")
            
            menu = st.radio(
                "Navigation",
                ["Home", "Employee", "More", "Settings"],
                key="navigation"
            )
            
            st.markdown("---")
            
            if st.button("Logout"):
                st.session_state.logged_in = False
                st.session_state.page = 'login'
                st.rerun()
        
        # Route to pages
        if menu == "Home":
            home_page()
        elif menu == "Employee":
            employee_page()
        elif menu == "More":
            more_menu()
        elif menu == "Settings":
            settings_page()

if __name__ == "__main__":
    main()