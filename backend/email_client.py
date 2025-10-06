import imaplib
import email
from email.header import decode_header
from tkinter import messagebox
from bs4 import BeautifulSoup


class EmailClient:
    def __init__(self, imap_server, email_id, password):
        self.imap_server = imap_server
        self.email_id = email_id
        self.password = password
        self.conn = None
        self.use_dummy = False

    def login(self):
        if not self.email_id or not self.password:
            messagebox.showerror("Invalid Input", "Please enter both Email and App Password.")
            if messagebox.askyesno("Use Dummy Data?", "Would you like to continue with dummy data?"):
                self.use_dummy = True
            return False

        try:
            self.conn = imaplib.IMAP4_SSL(self.imap_server, 993)
            self.conn.login(self.email_id, self.password)
            return True
        except imaplib.IMAP4.error as e:
            messagebox.showerror(
                "Login Failed",
                f"Authentication failed. Please check your email or app password.\n\nError: {e}"
            )
            if messagebox.askyesno("Work with Dummy Data?", "Would you like to continue with dummy data instead?"):
                self.use_dummy = True
            return False
        except Exception as e:
            messagebox.showerror("Login Failed", f"Unexpected error: {e}")
            return False

    def fetch_emails(self, start_date, end_date, limit=50):
        if self.use_dummy:
            from backend.dummy_data import get_dummy_emails
            dummy_emails = get_dummy_emails(start_date.strftime("%Y-%m-%d"),
                                            end_date.strftime("%Y-%m-%d"))
            for e in dummy_emails:
                e.update({
                    "start_date": start_date.strftime("%Y-%m-%d"),
                    "end_date": end_date.strftime("%Y-%m-%d"),
                    "emails_count": len(dummy_emails)
                })
            return dummy_emails

        if not self.conn:
            return []

        self.conn.select("inbox")
        start_str = start_date.strftime("%d-%b-%Y")
        end_str = end_date.strftime("%d-%b-%Y")

        status, messages = self.conn.search(None, f'(SINCE "{start_str}" BEFORE "{end_str}")')
        if status != "OK":
            messagebox.showinfo("No Emails Found", "No emails found in the selected date range.")
            return []

        email_ids = messages[0].split()[-limit:]  # fetch last 'limit' emails
        emails = []

        for eid in email_ids:
            res, msg_data = self.conn.fetch(eid, "(RFC822)")
            if res != "OK" or not msg_data:
                continue

            msg = email.message_from_bytes(msg_data[0][1])
            subject = self._decode_subject_line(msg)
            sender_name, sender_email = self._parse_sender_info(msg)
            body = self._extract_message_body(msg)

            emails.append({
                "name": sender_name,
                "email": sender_email,
                "subject": subject,
                "body": body,
                "date": msg.get("Date", "Unknown"),
                "start_date": start_date.strftime("%Y-%m-%d"),
                "end_date": end_date.strftime("%Y-%m-%d"),
            })

        for e in emails:
            e["emails_count"] = len(emails)

        if not emails:
            messagebox.showinfo("No Emails Found", "There are no emails in the selected date range.")

        return emails


    def _decode_subject_line(self, msg):
        raw_subject = msg.get("Subject", None)
        if not raw_subject:
            return "(No Subject)"
        parts = decode_header(raw_subject)
        decoded_parts = []
        for content, enc in parts:
            if isinstance(content, bytes):
                try:
                    decoded_parts.append(content.decode(enc or "utf-8", errors="replace"))
                except Exception:
                    decoded_parts.append(content.decode("utf-8", errors="replace"))
            else:
                decoded_parts.append(content)
        return " ".join(decoded_parts).strip()

    def _parse_sender_info(self, msg):
        from_line = msg.get("From", "Unknown Sender")
        if "<" in from_line and ">" in from_line:
            name_part, addr_part = from_line.split("<", 1)
            name = name_part.replace('"', "").strip()
            email_address = addr_part.replace(">", "").strip()
        else:
            name = from_line.strip()
            email_address = from_line.strip()
        return name, email_address

    def _extract_message_body(self, msg):
        def decode_part(part):
            payload = part.get_payload(decode=True)
            if not payload:
                return ""
            text = payload.decode("utf-8", errors="replace")
            if part.get_content_type() == "text/html":
                return BeautifulSoup(text, "html.parser").get_text("\n", strip=True)
            return text

        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_disposition() == "attachment":
                    continue
                if part.get_content_type() in ("text/plain", "text/html"):
                    content = decode_part(part)
                    if content:
                        return content.strip()
        else:
            return decode_part(msg).strip()
        return "(No Content)"


    def logout(self):
        if self.conn:
            try:
                self.conn.logout()
            except Exception:
                pass
