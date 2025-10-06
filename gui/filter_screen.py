import tkinter as tk
from tkinter import messagebox, ttk
from tkcalendar import DateEntry
from backend.dummy_data import get_dummy_emails
from backend.email_client import EmailClient
from gui.dashboard import Dashboard
from PIL import Image, ImageTk
import threading


class FilterScreen:

    def __init__(self, root):
        self.root = root
        self.root.title("Email Fetcher")
        self.root.geometry(f"{root.winfo_screenwidth()}x{root.winfo_screenheight()}")
        self.root.configure(bg="#f0f2f5")

        self._setup_background()
        self._create_header()
        self._create_main_frame()
        self._create_form_fields()
        self._create_progress_widgets()

    def _setup_background(self):
        try:
            img_path = r"C:\Users\kunal\PycharmProjects\assignment1_Kunal\assests\image.png"
            bg_img = Image.open(img_path)
            bg_img = bg_img.resize((self.root.winfo_screenwidth(),
                                    self.root.winfo_screenheight()),
                                   Image.Resampling.LANCZOS)
            self.bg_photo = ImageTk.PhotoImage(bg_img)

            tk.Label(self.root, image=self.bg_photo).place(x=0, y=0, relwidth=1, relheight=1)
        except Exception:
            pass

    def _create_header(self):
        header = tk.Frame(self.root, height=60, bg="#4169E1")
        header.pack(fill="x")

        tk.Label(
            header,
            text="📧 Email Fetcher",
            font=("Baloo", 20, "bold"),
            bg="#4169E1",
            fg="white"
        ).pack(side="left", padx=20, pady=10)

    def _create_main_frame(self):
        self.main_frame = tk.Frame(
            self.root,
            bg="#000080",
            padx=30, pady=30,
            highlightbackground="blue",
            highlightthickness=2
        )
        self.main_frame.place(relx=0.5, rely=0.5, anchor="center")

    def _create_form_fields(self):
        fields = [
            ("Email :", "email_entry", False),
            ("Password :", "password_entry", True),
        ]
        for i, (label_text, attr, is_password) in enumerate(fields):
            tk.Label(
                self.main_frame, text=label_text,
                bg="#f0f2f5", font=("Helvetica", 12)
            ).grid(row=i, column=0, sticky="w", pady=5)
            entry = tk.Entry(
                self.main_frame,
                width=30,
                font=("Helvetica", 12),
                show="*" if is_password else ""
            )
            entry.grid(row=i, column=1, pady=5, padx=5)
            setattr(self, attr, entry)

        tk.Label(self.main_frame, text="Start Date:", bg="#f0f2f5",
                 font=("Helvetica", 12)).grid(row=2, column=0, sticky="w", pady=5)
        self.start_date = DateEntry(
            self.main_frame, width=20, date_pattern="yyyy-mm-dd", font=("Helvetica", 12)
        )
        self.start_date.grid(row=2, column=1, pady=5, padx=5)

        tk.Label(self.main_frame, text="End Date:", bg="#f0f2f5",
                 font=("Helvetica", 12)).grid(row=3, column=0, sticky="w", pady=5)
        self.end_date = DateEntry(
            self.main_frame, width=20, date_pattern="yyyy-mm-dd", font=("Helvetica", 12)
        )
        self.end_date.grid(row=3, column=1, pady=5, padx=5)

        self.fetch_btn = tk.Button(
            self.main_frame, text="Fetch Emails",
            width=25, bg="#28a745", fg="white",
            font=("Helvetica", 12, "bold"),
            command=self._start_fetch_thread
        )
        self.fetch_btn.grid(row=4, column=0, columnspan=2, pady=20)

    def _create_progress_widgets(self):
        self.progress = ttk.Progressbar(self.main_frame, mode="indeterminate", length=250)
        self.progress.grid(row=5, column=0, columnspan=2, pady=5)
        self.progress.grid_remove()

        self.loading_label = tk.Label(
            self.main_frame,
            text="Loading emails, please wait...",
            font=("Helvetica", 10, "italic"),
            bg="#000080", fg="white"
        )
        self.loading_label.grid(row=6, column=0, columnspan=2, pady=5)
        self.loading_label.grid_remove()

    def _start_fetch_thread(self):
        self._show_loading_state()
        threading.Thread(target=self._fetch_emails, daemon=True).start()

    def _fetch_emails(self):
        email_id = self.email_entry.get().strip()
        password = self.password_entry.get().strip()
        start = self.start_date.get_date()
        end = self.end_date.get_date()

        client = EmailClient("imap.gmail.com", email_id, password)

        if client.login():
            # Live fetch mode
            self._open_dashboard(client=client, start=start, end=end, dynamic=True)
        elif client.use_dummy:
            # Dummy data fallback
            emails = get_dummy_emails(start, end)
            self._open_dashboard(emails=emails, start=start, end=end, dynamic=False)
        else:
            self._hide_loading_state()
            messagebox.showerror("Login Failed", "Unable to fetch emails or activate dummy mode.")


    def _open_dashboard(self, client=None, emails=None, start=None, end=None, dynamic=False):
        self.root.after(0, lambda: self._launch_dashboard(client, emails, start, end, dynamic))

    def _launch_dashboard(self, client, emails, start, end, dynamic):
        self._hide_loading_state()
        if dynamic:
            Dashboard(
                self.root, email_client=client,
                start=start, end=end,
                dynamic=True, auto_refresh=True, interval=60000,
                back_callback=self.show_login
            )
        else:
            Dashboard(
                self.root, emails=emails,
                start=start, end=end,
                dynamic=False,
                back_callback=self.show_login
            )


    def _show_loading_state(self):
        self.progress.grid()
        self.progress.start(10)
        self.loading_label.grid()
        self.fetch_btn.config(state="disabled")

    def _hide_loading_state(self):
        self.progress.stop()
        self.progress.grid_remove()
        self.loading_label.grid_remove()
        self.fetch_btn.config(state="normal")

    def show_login(self):
        self.email_entry.delete(0, tk.END)
        self.password_entry.delete(0, tk.END)
        self.start_date.set_date("")
        self.end_date.set_date("")
        self.root.deiconify()
