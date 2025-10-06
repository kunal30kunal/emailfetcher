import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import csv
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet


class Dashboard:
    def __init__(self, root, email_client=None, emails=None,
                 start=None, end=None,
                 dynamic=False, auto_refresh=False, interval=60000,
                 back_callback=None):
        self.root = root
        self.email_client = email_client
        self.dynamic = dynamic
        self.auto_refresh = auto_refresh
        self.interval = interval
        self.start = start
        self.end = end
        self.back_callback = back_callback
        self.dark_mode = False

        self.static_emails = emails or []
        self.filtered_emails = []

        self._initialize_window()
        self._create_header()
        self._create_toolbar()
        self._create_table()

        self.refresh_emails()

        if self.dynamic and self.auto_refresh:
            self.win.after(self.interval, self.refresh_emails)


    def _initialize_window(self):
        self.root.withdraw()
        self.win = tk.Toplevel(self.root)
        self.win.title("📊 Email Dashboard")
        self.win.geometry(f"{self.root.winfo_screenwidth()}x{self.root.winfo_screenheight()}")
        self.win.configure(bg="#f8f9fa")

    def _create_header(self):
        header = tk.Frame(self.win, bg="#4169E1", height=60)
        header.pack(fill="x")

        if self.back_callback:
            tk.Button(
                header, text="⬅ Back", bg="#FF4040", fg="white",
                font=("Helvetica", 10, "bold"), relief="flat",
                padx=10, pady=5, command=self.go_back
            ).pack(side="left", padx=15, pady=10)

        tk.Label(
            header, text="📧 Email Dashboard",
            font=("Arial Rounded MT Bold", 22),
            bg="#4169E1", fg="white"
        ).pack(side="left", padx=20)

    def _create_toolbar(self):
        toolbar = tk.Frame(self.win, bg="#ecf0f1", height=50)
        toolbar.pack(fill="x", pady=2)


        tk.Label(toolbar, text="🔍 Search:", bg="#ecf0f1",
                 font=("Helvetica", 11, "bold")).pack(side="left", padx=5)

        self.search_var = tk.StringVar()
        search_entry = tk.Entry(toolbar, textvariable=self.search_var,
                                width=40, font=("Helvetica", 11))
        search_entry.pack(side="left", padx=5, ipady=3)
        search_entry.bind("<KeyRelease>", lambda e: self.apply_search_filter())
        self._create_toolbar_button(toolbar, "📤 Export CSV", self.export_csv, "#3498DB")
        self._create_toolbar_button(toolbar, "📄 Export PDF", self.export_pdf, "#9B59B6")
        self._create_toolbar_button(toolbar, "🌙 Toggle Dark Mode", self.toggle_theme, "#34495E")
        self._create_toolbar_button(toolbar, "🔄 Fetch Emails", self.refresh_emails, "#27AE60")

        self.count_label = tk.Label(
            toolbar, text="Emails Count: 0",
            bg="#ecf0f1", font=("Helvetica", 11, "bold"), fg="#2C3E50"
        )
        self.count_label.pack(side="right", padx=20)

    def _create_toolbar_button(self, parent, text, command, color):
        """Helper to create styled toolbar buttons."""
        tk.Button(
            parent, text=text, command=command,
            bg=color, fg="white", font=("Helvetica", 10, "bold"),
            relief="flat", padx=10, pady=5
        ).pack(side="left", padx=8)

    def _create_table(self):
        """Create a table (Treeview) for displaying emails."""
        self.frame = tk.Frame(self.win, bg="white")
        self.frame.pack(fill="both", expand=True, padx=20, pady=20)

        columns = ("#", "Name", "Email Address", "Start Date", "End Date", "Subject", "Body")
        self.tree = ttk.Treeview(self.frame, columns=columns, show="headings", height=25)

        style = ttk.Style()
        style.configure("Treeview.Heading", font=("Helvetica", 11, "bold"))
        style.configure("Treeview", font=("Helvetica", 10), rowheight=28)

        widths = [60, 180, 220, 110, 110, 250, 350]
        for col, w in zip(columns, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="w")

        self.tree.pack(fill="both", expand=True)


    def refresh_emails(self):
        if self.dynamic and self.email_client:
            emails = self.email_client.fetch_emails(self.start, self.end)
        else:
            emails = self.static_emails
        self.filtered_emails = emails
        self._update_table(emails)

    def _update_table(self, emails):
        for row in self.tree.get_children():
            self.tree.delete(row)

        for i, mail in enumerate(emails, start=1):
            body_preview = mail["body"][:200].replace("\n", " ").replace("\r", " ")
            self.tree.insert("", "end", values=(
                i,
                mail["name"],
                mail["email"],
                self.start.strftime("%Y-%m-%d"),
                self.end.strftime("%Y-%m-%d"),
                mail["subject"],
                body_preview
            ))

        self.count_label.config(text=f"Emails Count: {len(emails)}")

    def apply_search_filter(self):

        query = self.search_var.get().strip().lower()
        if not query:
            self._update_table(self.filtered_emails)
            return
        filtered = [
            m for m in self.filtered_emails if
            any(query in str(m[field]).lower() for field in ("name", "email", "subject", "body"))
        ]
        self._update_table(filtered)


    def export_csv(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("CSV Files", "*.csv")]
        )
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["#", "Name", "Email Address", "Start Date", "End Date", "Subject", "Body"])
                for row_id in self.tree.get_children():
                    writer.writerow(self.tree.item(row_id)["values"])
            messagebox.showinfo("Export Complete", f"Emails successfully saved as CSV:\n{path}")
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to save CSV file.\n\nDetails: {e}")

    def export_pdf(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".pdf", filetypes=[("PDF Files", "*.pdf")]
        )
        if not path:
            return
        try:
            doc = SimpleDocTemplate(path, pagesize=A4)
            styles = getSampleStyleSheet()
            story = [
                Paragraph("<b>📧 Email Dashboard Export</b>", styles["Title"]),
                Spacer(1, 20)
            ]

            for row_id in self.tree.get_children():
                vals = self.tree.item(row_id)["values"]
                story.extend([
                    Paragraph(f"<b>{vals[0]}. {vals[5]}</b>", styles["Heading2"]),
                    Paragraph(f"From: {vals[1]} &lt;{vals[2]}&gt;", styles["Normal"]),
                    Paragraph(f"Date Range: {vals[3]} → {vals[4]}", styles["Normal"]),
                    Spacer(1, 8),
                    Paragraph(str(vals[6]), styles["Normal"]),
                    Spacer(1, 15)
                ])

            doc.build(story)
            messagebox.showinfo("Export Complete", f"Emails successfully exported to PDF:\n{path}")
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to save PDF file.\n\nDetails: {e}")

    def toggle_theme(self):
        """Switch between light and dark dashboard themes."""
        style = ttk.Style()
        if not self.dark_mode:
            self.dark_mode = True
            self.win.configure(bg="#121212")
            style.configure("Treeview", background="#1e1e1e", foreground="white",
                            fieldbackground="#1e1e1e")
        else:
            self.dark_mode = False
            self.win.configure(bg="#f8f9fa")
            style.configure("Treeview", background="white", foreground="black",
                            fieldbackground="white")


    def go_back(self):
        self.win.destroy()
        self.root.deiconify()
        if self.back_callback:
            self.back_callback()
