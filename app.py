# app.py - Streamlit frontend
import streamlit as st
from storage import load_tasks, add_task, update_task, delete_task, save_tasks
from utils import is_overdue, parse_iso_or_none
from datetime import datetime
import pandas as pd

st.set_page_config(page_title="TaskMaster", layout="wide")

st.title("TaskMaster — Personal Task Manager")

# Sidebar: Add Task
with st.sidebar.form("add_task_form"):
    st.header("Add a task")
    title = st.text_input("Title", "")
    description = st.text_area("Description", "")
    priority = st.selectbox("Priority", ["Low", "Medium", "High"], index=1)
    tags_raw = st.text_input("Tags (comma-separated)", "")
    due_date = st.date_input("Due date (optional)", value=None)
    submitted = st.form_submit_button("Add Task")
    if submitted:
        tags = [t.strip() for t in tags_raw.split(",") if t.strip()]
        due_iso = None
        if due_date:
            # set time to end of day UTC
            due_iso = datetime.combine(due_date, datetime.max.time()).isoformat()
        add_task(title=title, description=description, priority=priority, tags=tags, due_date=due_iso)
        st.success("Task added!")
        st.experimental_rerun()

# Main - load tasks
tasks = load_tasks()
df = pd.DataFrame(tasks)

# Top filters
st.markdown("### Filters & Search")
col1, col2, col3, col4 = st.columns([3,2,2,3])
search = col1.text_input("Search title or description")
priority_filter = col2.multiselect("Priority", options=["Low","Medium","High"], default=[])
tag_choices = sorted({tag for t in tasks for tag in t.get("tags", [])})
tag_filter = col3.multiselect("Tags", options=tag_choices, default=[])
status_filter = col4.selectbox("Status", options=["All", "Pending", "Completed", "Overdue"], index=0)

# Apply filters
def matches(task):
    if search:
        q = search.lower()
        if q not in (task.get("title","").lower() + task.get("description","").lower()):
            return False
    if priority_filter and task.get("priority") not in priority_filter:
        return False
    if tag_filter:
        if not set(tag_filter).intersection(set(task.get("tags", []))):
            return False
    if status_filter == "Pending" and task.get("completed"):
        return False
    if status_filter == "Completed" and not task.get("completed"):
        return False
    if status_filter == "Overdue" and not is_overdue(task):
        return False
    return True

filtered = [t for t in tasks if matches(t)]

# Analytics
st.markdown("### Analytics")
col_a, col_b, col_c, col_d = st.columns(4)
col_a.metric("Total tasks", len(tasks))
col_b.metric("Completed", sum(1 for t in tasks if t.get("completed")))
col_c.metric("Pending", sum(1 for t in tasks if not t.get("completed")))
col_d.metric("Overdue", sum(1 for t in tasks if is_overdue(t)))

st.markdown("---")
st.markdown(f"### Tasks ({len(filtered)})")
for task in filtered:
    cols = st.columns([6,1,1,1])
    left = cols[0]
    left.markdown(f"**{task.get('title')}**  \n{task.get('description')}")
    left.write(f"Tags: {', '.join(task.get('tags',[]))}")
    left.write(f"Priority: {task.get('priority')}")
    if task.get("due_date"):
        due = parse_iso_or_none(task.get("due_date"))
        left.write(f"Due: {due.date().isoformat() if due else task.get('due_date')}")
    if task.get("completed"):
        cols[1].success("✔ Done")
    else:
        if is_overdue(task):
            cols[1].warning("Overdue")
        else:
            cols[1].info("Pending")

    # Action buttons
    btn_col = cols[2]
    if task.get("completed"):
        if btn_col.button("Mark Undone", key=f"undone_{task['id']}"):
            update_task(task["id"], {"completed": False})
            st.experimental_rerun()
    else:
        if btn_col.button("Mark Done", key=f"done_{task['id']}"):
            update_task(task["id"], {"completed": True})
            st.experimental_rerun()

    del_col = cols[3]
    if del_col.button("Delete", key=f"del_{task['id']}"):
        delete_task(task["id"])
        st.experimental_rerun()

st.markdown("---")
st.markdown("### Save / Export")
if st.button("Export tasks to JSON"):
    st.download_button("Download JSON", data=pd.DataFrame(tasks).to_json(orient="records", indent=2), file_name="tasks_export.json", mime="application/json")
