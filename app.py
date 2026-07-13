import streamlit as st
import pandas as pd
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import zipfile
import os
import shutil

st.set_page_config(page_title="Sheba Emailer v2", page_icon="📧")
st.title("📧 Pro Email Automation Tool")

# --- সেকশন ১: লগইন তথ্য ---
st.sidebar.header("Login Credentials")
email_user = st.sidebar.text_input("Sender Gmail")
email_pass = st.sidebar.text_input("App Password", type="password")

# --- সেকশন ২: ইমেইল কন্টেন্ট (যেখানে আপনি সাবজেক্ট ও বডি পরিবর্তন করবেন) ---
st.header("📝 Email Content")
custom_subject = st.text_input("Enter Email Subject", placeholder="Example: Salary Due Slip - June 2025")

# ইমেইল বডি লেখার জায়গা (এখানে ডিফল্ট হিসেবে আপনার আগের মেসেজটি থাকবে)
default_body = """Good day {name},

As mentioned earlier, please find attached your Due Slip reflecting the earned salary dues calculated for the period June–December 2025.

Regards,
People & Organization
Sheba Platform Limited"""

custom_body = st.text_area("Enter Email Body", value=default_body, height=300)
st.info("💡 Tip: Use {name} and {emp_id} in the body. They will be replaced automatically.")

# --- সেকশন ৩: ফাইল আপলোড ---
st.header("📂 Upload Files")
uploaded_excel = st.file_uploader("Upload Excel (data.xlsx)", type=["xlsx"])
uploaded_zip = st.file_uploader("Upload Attachments (ZIP)", type=["zip"])

# --- সেকশন ৪: মেইল পাঠানোর লজিক ---
if st.button("🚀 Send All Emails"):
    if not (uploaded_excel and uploaded_zip and email_user and email_pass and custom_subject and custom_body):
        st.error("Please fill all fields and upload files!")
    else:
        try:
            if os.path.exists("temp_files"):
                shutil.rmtree("temp_files")
            os.makedirs("temp_files")

            with zipfile.ZipFile(uploaded_zip, 'r') as zip_ref:
                zip_ref.extractall("temp_files")
            
            df = pd.read_excel(uploaded_excel)
            
            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login(email_user, email_pass)
            
            progress_bar = st.progress(0)
            
            for index, row in df.iterrows():
                # ডাইনামিক ডাটা
                name = str(row['Name'])
                emp_id = str(row['EmpID'])
                receiver_email = str(row['Email'])
                file_name = str(row['FileName'])

                msg = MIMEMultipart()
                msg['From'] = f"HR Department <{email_user}>"
                msg['To'] = receiver_email
                
                # ১. সাবজেক্ট কাস্টমাইজ করা (যদি সাবজেক্টেও নাম বা আইডি চান)
                msg['Subject'] = custom_subject.format(name=name, emp_id=emp_id)

                # ২. বডি কাস্টমাইজ করা
                formatted_body = custom_body.format(name=name, emp_id=emp_id)
                msg.attach(MIMEText(formatted_body, 'plain'))

                # ফাইল অ্যাটাচমেন্ট
                found_file = False
                for root, dirs, files in os.walk("temp_files"):
                    if file_name in files:
                        file_path = os.path.join(root, file_name)
                        with open(file_path, "rb") as f:
                            part = MIMEBase('application', 'octet-stream')
                            part.set_payload(f.read())
                            encoders.encode_base64(part)
                            part.add_header('Content-Disposition', f"attachment; filename={file_name}")
                            msg.attach(part)
                        found_file = True
                        break
                
                if found_file:
                    server.send_message(msg)
                    st.write(f"✅ Sent: {name}")
                else:
                    st.warning(f"❌ Missing: {file_name}")
                
                progress_bar.progress((index + 1) / len(df))

            server.quit()
            st.balloons()
            st.success("Task Complete!")
            shutil.rmtree("temp_files")

        except Exception as e:
            st.error(f"Something went wrong: {e}")
