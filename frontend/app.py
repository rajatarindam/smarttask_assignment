import streamlit as st
from utils import signup_user, login_user, get_tasks, create_task, update_task, delete_task

# --------------------
# Session state
# --------------------
if "user" not in st.session_state:
    st.session_state.user = None
if "token" not in st.session_state:
    st.session_state.token = None

# --------------------
# Login Page
# --------------------
def login_page():
    st.title("Login")
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        data, status = login_user(email, password)
        if status == 200:
            st.session_state.user = data.get("user")
            st.session_state.token = data.get("access_token")
            st.success(f"Welcome {st.session_state.user['name']}!")
            st.rerun()
        else:
            st.error(f"Error: {data.get('detail', 'Login failed')}")

# --------------------
# Signup Page
# --------------------
def signup_page():
    st.title("Sign Up")
    name = st.text_input("Name")
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")

    if st.button("Sign Up"):
        data, status = signup_user(name, email, password)
        if status in [200, 201]:
            st.success("User created successfully! You can login now.")
        else:
            st.error(f"Error: {data.get('detail', 'Signup failed')}")

# --------------------
# Dashboard Page
# --------------------
def dashboard_page():
    st.title("Dashboard")
    st.write(f"Logged in as: {st.session_state.user['name']} ({st.session_state.user['email']})")

    # Add task
    st.subheader("Add Task")
    title = st.text_input("Title")
    description = st.text_area("Description")
    if st.button("Create Task"):
        if not title or not description:
            st.error("Please fill in both title and description")
        else:
            task, status = create_task(st.session_state.token, title, description)
            if status == 200:
                st.success(f"Task '{task.get('title', '')}' created!")
                st.rerun()
            else:
                st.error(f"Error: {task.get('detail', 'Failed to create task')}")

    # List tasks
    st.subheader("Your Tasks")
    tasks, status = get_tasks(st.session_state.token)
    if status == 200 and isinstance(tasks, list):
        if len(tasks) == 0:
            st.info("No tasks yet. Create your first task above!")
        else:
            for t in tasks:
                with st.container():
                    st.markdown("---")
                    st.write(f"**{t.get('title', 'N/A')}** - Status: `{t.get('status', 'pending')}`")
                    st.write(f"*{t.get('description', 'No description')}*")
                    
                    col1, col2, col3 = st.columns([1, 2, 1])
                    with col1:
                        if st.button("Delete", key=f"del_{t.get('id', '')}"):
                            result, delete_status = delete_task(st.session_state.token, t.get('id'))
                            if delete_status == 200:
                                st.success("Task deleted!")
                                st.rerun()
                            else:
                                st.error(f"Error: {result.get('detail', 'Failed to delete task')}")
                    
                    with col2:
                        current_status = t.get('status', 'pending')
                        status_index = 0 if current_status == 'pending' else 1
                        new_status = st.selectbox(
                            "Change status", 
                            ["pending", "completed"], 
                            index=status_index, 
                            key=f"status_{t.get('id', '')}"
                        )
                        if new_status != current_status:
                            if st.button("Update Status", key=f"upd_status_{t.get('id', '')}"):
                                result, update_status = update_task(
                                    st.session_state.token, 
                                    t.get('id'), 
                                    None, 
                                    None, 
                                    new_status
                                )
                                if update_status == 200:
                                    st.success("Task updated!")
                                    st.rerun()
                                else:
                                    st.error(f"Error: {result.get('detail', 'Failed to update task')}")
                    
                    with col3:
                        if st.button("Edit", key=f"edit_{t.get('id', '')}"):
                            st.session_state[f"editing_{t.get('id', '')}"] = True
                            st.rerun()
                    
                    # Edit mode
                    if st.session_state.get(f"editing_{t.get('id', '')}", False):
                        with st.form(key=f"edit_form_{t.get('id', '')}"):
                            new_title = st.text_input("Title", value=t.get('title', ''), key=f"edit_title_{t.get('id', '')}")
                            new_description = st.text_area("Description", value=t.get('description', ''), key=f"edit_desc_{t.get('id', '')}")
                            col_submit, col_cancel = st.columns(2)
                            with col_submit:
                                if st.form_submit_button("Save"):
                                    result, update_status = update_task(
                                        st.session_state.token,
                                        t.get('id'),
                                        new_title,
                                        new_description,
                                        None
                                    )
                                    if update_status == 200:
                                        st.session_state[f"editing_{t.get('id', '')}"] = False
                                        st.success("Task updated!")
                                        st.rerun()
                                    else:
                                        st.error(f"Error: {result.get('detail', 'Failed to update task')}")
                            with col_cancel:
                                if st.form_submit_button("Cancel"):
                                    st.session_state[f"editing_{t.get('id', '')}"] = False
                                    st.rerun()
    elif status == 401:
        st.error("Session expired. Please login again.")
        st.session_state.user = None
        st.session_state.token = None
        st.rerun()
    else:
        error_msg = tasks.get('detail', 'Failed to fetch tasks') if isinstance(tasks, dict) else 'Failed to fetch tasks'
        st.warning(f"Error: {error_msg}")

# --------------------
# Page navigation
# --------------------
def main():
    st.sidebar.title("Navigation")
    
    # Logout button
    if st.session_state.user and st.session_state.token:
        if st.sidebar.button("Logout"):
            st.session_state.user = None
            st.session_state.token = None
            st.rerun()
        st.sidebar.write(f"**Logged in as:** {st.session_state.user.get('name', 'User')}")
    
    page = st.sidebar.radio("Go to", ["Login", "Sign Up", "Dashboard"])

    if page == "Login":
        login_page()
    elif page == "Sign Up":
        signup_page()
    elif page == "Dashboard":
        if st.session_state.user and st.session_state.token:
            dashboard_page()
        else:
            st.warning("Please login first.")

if __name__ == "__main__":
    main()