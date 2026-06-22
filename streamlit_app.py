import streamlit as st
import sqlite3
import os

# --- ប្រព័ន្ធទិន្នន័យ SQLite ---
def init_db():
    conn = sqlite3.connect('documents.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS docs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            desc TEXT,
            date TEXT,
            file_name TEXT,
            file_data BLOB
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# --- រៀបចំផ្ទៃកម្មវិធីលើទូរសព្ទ (UI) ---
st.set_page_config(page_title="ប្រព័ន្ធគ្រប់គ្រងឯកសារ", layout="centered")
st.title("📄 ប្រព័ន្ធគ្រប់គ្រងឯកសារមន្ត្រីមូលដ្ឋាន")
st.write("ជំនាន់ Web App សម្រាប់ទូរសព្ទដៃ និងកុំព្យូទ័រ")

# បង្កើត Tab ពីរ៖ បញ្ចូលឯកសារ និង មើលឯកសារ
tab1, tab2 = st.tabs(["📥 បញ្ជូនឯកសារចូល", "📋 បញ្ជីឯកសារក្នុងប្រព័ន្ធ"])

# --- TAB 1: បញ្ចូលឯកសារ ---
with tab1:
    st.subheader("បញ្ចូលឯកសារថ្មី")
    doc_name = st.text_input("ឈ្មោះឯកសារ (Document Name):")
    doc_desc = st.text_input("ការពណ៌នាខ្លីៗ (Description):")
    doc_date = st.date_input("កាលបរិច្ឆេទឯកសារ (Document Date):")
    uploaded_file = st.file_uploader("ជ្រើសរើសហ្វាយ (Browse File):", type=None)

    if st.button("រក្សាទុកក្នុងប្រព័ន្ធ (Save)"):
        if doc_name and uploaded_file:
            file_bytes = uploaded_file.read()
            conn = sqlite3.connect('documents.db')
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO docs (name, desc, date, file_name, file_data) VALUES (?, ?, ?, ?, ?)",
                (doc_name, doc_desc, str(doc_date), uploaded_file.name, file_bytes)
            )
            conn.commit()
            conn.close()
            st.success("🎉 ឯកសារត្រូវបានរក្សាទុកបានជោគជ័យ!")
        else:
            st.warning("⚠️ សូមបំពេញឈ្មោះ និងជ្រើសរើសហ្វាយជាមុនសិន!")

# --- TAB 2: បញ្ជីឯកសារ និងទាញយក/លុប ---
with tab2:
    st.subheader("បញ្ជីឯកសារដែលអាចទាញយកបាន")
    conn = sqlite3.connect('documents.db')
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, desc, date, file_name, file_data FROM docs ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        st.info("មិនទាន់មានឯកសារនៅក្នុងប្រព័ន្ធឡើយ។")
    
    for row in rows:
        db_id, name, desc, date, f_name, f_data = row
        
        # បង្ហាញប្រអប់ព័ត៌មានឯកសារនីមួយៗ
        with st.container():
            st.markdown(f"### 📄 {name} `[{date}]`")
            st.write(f"**ពណ៌នា:** {desc} | **ហ្វាយដើម:** {f_name}")
            
            col1, col2 = st.columns(2)
            # ប៊ូតុងទាញយក (Download)
            with col1:
                st.download_button(
                    label="📥 ទាញយក (Download)",
                    data=f_data,
                    file_name=f_name,
                    key=f"dl_{db_id}"
                )
            # ប៊ូតុងលុប (Delete)
            with col2:
                if st.button("❌ លុបចោល (Delete)", key=f"del_{db_id}"):
                    conn = sqlite3.connect('documents.db')
                    cursor = conn.cursor()
                    cursor.execute("DELETE FROM docs WHERE id = ?", (db_id,))
                    conn.commit()
                    conn.close()
                    st.rerun() # Refresh ទំព័រឡើងវិញ
            st.write("---")