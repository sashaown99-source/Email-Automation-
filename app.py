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

st.set_page_config(page_title="Sheba Platform Emailer", page_icon="📧")
st.title("📧 HR Due Slip Automation")
st.info("Upload Excel and a ZIP file of attachments to send emails.")

# ইনপুট সেকশন
col1, col2 = st.columns(2)
with col1:
    email_user = st.text_input("Your Gmail Address")
with col2:
    email_pass = st.text_input("Your App Password", type="password")

uploaded_excel = st.file_uploader("1. Upload Data Excel (data.xlsx)", type=["xlsx"])
uploaded_zip = st.file_uploader("2. Upload Attachments (ZIP folder)", type=["zip"])

if st.button("🚀 Start Sending Emails"):
    if not (uploaded_excel and uploaded_zip and email_user and email_pass):
        st.error("Please fill all fields and upload files!")
    else:
        try:
            # সাময়িক ফোল্ডার তৈরি
            if os.path.exists("temp_files"):
                shutil.rmtree("temp_files")
            os.makedirs("temp_files")

            # জিপ ফাইল এক্সট্রাক্ট করা
            with zipfile.ZipFile(uploaded_zip, 'r') as zip_ref:
                zip_ref.extractall("temp_files")
            
            df = pd.read_excel(uploaded_excel)
            
            # SMTP কানেকশন
            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login(email_user, email_pass)
            
            progress_bar = st.progress(0)
            total = len(df)

            for index, row in df.iterrows():
                name = str(row['Name'])
                receiver_email = str(row['Email'])
                emp_id = str(row['EmpID'])
                file_name = str(row['FileName'])

                msg = MIMEMultipart()
                msg['From'] = f"People & Organization <{email_user}>"
                msg['To'] = receiver_email
                msg['Subject'] = f"Due Slip for the period June–December 2025 - {name} ({emp_id})"

                # আপনার দেওয়া ইমেইল বডি
                body = f"""Good day {name},

As mentioned earlier, please find attached your Due Slip reflecting the earned salary dues calculated for the period June–December 2025.

Kindly review the document carefully and acknowledge receipt by signing the Declaration section. This is a critical requirement for completing your clearance documentation and processing your due payment.

Please note that these due slips cover only the period up to December 2025. The reconciliation for the remaining period (January–March 2026) is currently in progress, and those eligible will receive separate due slips for that period once finalized.

After review, we request you to share a signed copy (scanned or clear photo) with the HR team to confirm your acceptance.

The final settlement process will proceed upon receipt of the duly signed Due Slip and completion of all necessary clearance formalities.

For any queries, please use our only official communication channel and email us at hr@sheba.xyz.

We appreciate your cooperation in ensuring a smooth closure of the process.

Regards,
People & Organization
Sheba Platform Limited"""

                msg.attach(MIMEText(body, 'plain'))

                # ফাইল খুজে বের করা (জিপের ভেতর থাকলে অনেক সময় সাবফোল্ডারে থাকে)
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
                    st.write(f"✅ Sent to: {name} ({receiver_email})")
                else:
                    st.warning(f"❌ File not found for: {name} (File: {file_name})")
                
                # প্রগ্রেস আপডেট
                progress_bar.progress((index + 1) / total)

            server.quit()
            st.balloons()
            st.success("All emails processed successfully!")
            
            # কাজ শেষ হলে ফোল্ডার ডিলিট করা
            shutil.rmtree("temp_files")

        except Exception as e:
            st.error(f"Error: {e}")