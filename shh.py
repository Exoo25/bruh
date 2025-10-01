import streamlit as st
import json
import time

import os

BASE_DIR = "static"  # Streamlit automatically serves this
os.makedirs(BASE_DIR, exist_ok=True)

# ---------------- CONFIG ----------------
BASE_DIR = "shared_files"
GROUPS_FILE = "groups.json"

# ---------------- HELPERS ----------------
def load_groups():
    if os.path.exists(GROUPS_FILE):
        with open(GROUPS_FILE, "r") as f:
            return json.load(f)
    return {}

def save_groups(groups):
    with open(GROUPS_FILE, "w") as f:
        json.dump(groups, f)

def file_info(path):
    size = os.path.getsize(path) / 1024  # KB
    upload_time = time.ctime(os.path.getctime(path))
    return f"{size:.2f} KB | Uploaded: {upload_time}"

# ---------------- INIT ----------------
os.makedirs(BASE_DIR, exist_ok=True)
groups = load_groups()

# ---------------- UI ----------------
st.title("📂 Group-Based File Transfer")

# Show existing groups
st.sidebar.header("Groups")
group_names = list(groups.keys())

selected_group = st.sidebar.selectbox("Choose a group", ["(None)"] + group_names)

# Create new group
st.sidebar.subheader("➕ Create New Group")
new_group = st.sidebar.text_input("Group name")
new_pass = st.sidebar.text_input("Password for group", type="password")
if st.sidebar.button("Create Group"):
    if not new_group.strip():
        st.sidebar.error("❌ Group name required")
    elif new_group in groups:
        st.sidebar.error("❌ Group already exists")
    elif not new_pass.strip():
        st.sidebar.error("❌ Password required")
    else:
        groups[new_group] = new_pass
        save_groups(groups)
        os.makedirs(os.path.join(BASE_DIR, new_group), exist_ok=True)
        st.sidebar.success(f"✅ Group '{new_group}' created")

# If a group is selected
if selected_group != "(None)":
    st.header(f"📁 Group: {selected_group}")

    # Password check
    entered_pass = st.text_input(f"Enter password for '{selected_group}'", type="password")
    if entered_pass == groups[selected_group]:
        group_path = os.path.join(BASE_DIR, selected_group)

        # File upload
        st.subheader("⬆️ Upload File")
        uploaded_file = st.file_uploader("Choose a file", type=None)
        if uploaded_file:
            save_path = os.path.join(group_path, uploaded_file.name)
            with open(save_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            st.success(f"✅ File uploaded: {uploaded_file.name}")

        # File list
        st.subheader("📄 Files")
        files = os.listdir(group_path)
        if files:
            for file in files:
                file_path = os.path.join(group_path, file)
                col1, col2, col3,col4 = st.columns([2,1,1,2])

                with col1:
                    st.write(f"📄 **{file}**")
                    st.caption(file_info(file_path))

                with col2:
                    with open(file_path, "rb") as f:
                        st.download_button("⬇️ Download", f, file_name=file)
                        

                with col3:
                    if st.button("🗑️ Delete", key=file):
                        os.remove(file_path)
                        st.warning(f"Deleted {file}")
                        st.rerun()
                with col4:
                    if st.button("🔗 Link", key=f"link_{file}"):
                        file_url = f"/static/{selected_group}/{file}"
                        st.info(f"Link: {file_url}")
                        st.write(f"[Open Link]({file_url})")

        else:
            st.info("No files uploaded yet.")

        # Group management
        st.subheader("⚙️ Manage Group")
        colA, colB = st.columns(2)

        with colA:
            new_name = st.text_input("Rename group to")
            pass_rename = st.text_input("Password (for rename)", type="password", key="rename_pass")
            if st.button("Rename Group"):
                if pass_rename == groups[selected_group]:
                    new_path = os.path.join(BASE_DIR, new_name)
                    if new_name.strip() and new_name not in groups:
                        os.rename(group_path, new_path)
                        groups[new_name] = groups.pop(selected_group)
                        save_groups(groups)
                        st.success(f"✅ Renamed to {new_name}")
                        st.rerun()
                    else:
                        st.error("❌ Invalid or duplicate name")
                else:
                    st.error("❌ Wrong password")

        with colB:
            pass_delete = st.text_input("Password (for delete)", type="password", key="delete_pass")
            if st.button("Delete Group"):
                if pass_delete == groups[selected_group]:
                    # delete folder and files
                    for f in os.listdir(group_path):
                        os.remove(os.path.join(group_path, f))
                    os.rmdir(group_path)
                    groups.pop(selected_group)
                    save_groups(groups)
                    st.warning(f"❌ Group '{selected_group}' deleted")
                    st.rerun()
                else:
                    st.error("❌ Wrong password")
    else:
        st.warning("🔒 Enter correct password to access this group.")
