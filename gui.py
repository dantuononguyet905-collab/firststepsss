import os
import threading
from datetime import datetime, timedelta
import customtkinter as ctk
from ozon_api import OzonClient
from analytics import calculate_financials

# Ozon Brand Colors
OZON_BLUE = "#005bff"
OZON_MAGENTA = "#f91155"

ctk.set_appearance_mode("System")  # Modes: system (default), light, dark
ctk.set_default_color_theme("blue")  # Themes: blue (default), dark-blue, green

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Ozon Seller Financial Analytics")
        self.geometry("600x700")

        # Configure Grid
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(5, weight=1)

        # Title Label
        self.title_label = ctk.CTkLabel(self, text="Ozon Seller Analytics", font=ctk.CTkFont(size=24, weight="bold"), text_color=OZON_BLUE)
        self.title_label.grid(row=0, column=0, columnspan=2, padx=20, pady=(20, 10))

        # Client ID Input
        self.client_id_label = ctk.CTkLabel(self, text="Client ID:")
        self.client_id_label.grid(row=1, column=0, padx=20, pady=10, sticky="e")
        self.client_id_entry = ctk.CTkEntry(self, placeholder_text="Enter Ozon Client ID")
        self.client_id_entry.grid(row=1, column=1, padx=20, pady=10, sticky="ew")
        # Try to pre-fill from env
        env_client_id = os.getenv('OZON_CLIENT_ID')
        if env_client_id:
            self.client_id_entry.insert(0, env_client_id)

        # API Key Input
        self.api_key_label = ctk.CTkLabel(self, text="API Key:")
        self.api_key_label.grid(row=2, column=0, padx=20, pady=10, sticky="e")
        self.api_key_entry = ctk.CTkEntry(self, placeholder_text="Enter Ozon API Key", show="*")
        self.api_key_entry.grid(row=2, column=1, padx=20, pady=10, sticky="ew")
        # Try to pre-fill from env
        env_api_key = os.getenv('OZON_API_KEY')
        if env_api_key:
            self.api_key_entry.insert(0, env_api_key)

        # Days Input
        self.days_label = ctk.CTkLabel(self, text="Days to Analyze:")
        self.days_label.grid(row=3, column=0, padx=20, pady=10, sticky="e")
        self.days_entry = ctk.CTkEntry(self, placeholder_text="e.g. 30")
        self.days_entry.insert(0, "30")
        self.days_entry.grid(row=3, column=1, padx=20, pady=10, sticky="ew")

        # Fetch Button
        self.fetch_button = ctk.CTkButton(self, text="Fetch and Analyze", command=self.start_analysis, fg_color=OZON_MAGENTA, hover_color="#c80e44")
        self.fetch_button.grid(row=4, column=0, columnspan=2, padx=20, pady=20)

        # Results Text Area
        self.results_textbox = ctk.CTkTextbox(self, width=560, height=300, font=ctk.CTkFont(family="Courier", size=14))
        self.results_textbox.grid(row=5, column=0, columnspan=2, padx=20, pady=(0, 20), sticky="nsew")

    def start_analysis(self):
        # Disable button and show loading state
        self.fetch_button.configure(state="disabled", text="Analyzing...")
        self.results_textbox.delete("0.0", "end")
        self.results_textbox.insert("end", "Initializing Client...\n")

        # Run in a separate thread so GUI doesn't freeze
        threading.Thread(target=self.run_analysis, daemon=True).start()

    def run_analysis(self):
        client_id = self.client_id_entry.get().strip()
        api_key = self.api_key_entry.get().strip()
        days_str = self.days_entry.get().strip()

        if not client_id or not api_key:
            self.update_results("Error: Client ID and API Key must be provided.\n")
            self.reset_button()
            return

        try:
            days = int(days_str)
        except ValueError:
            self.update_results("Error: Days must be an integer.\n")
            self.reset_button()
            return

        try:
            client = OzonClient(client_id=client_id, api_key=api_key)
        except Exception as e:
            self.update_results(f"Initialization Error: {e}\n")
            self.reset_button()
            return

        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)

        date_to = end_date.strftime("%Y-%m-%dT%H:%M:%S.000Z")
        date_from = start_date.strftime("%Y-%m-%dT%H:%M:%S.000Z")

        self.update_results(f"Fetching transactions from {date_from[:10]} to {date_to[:10]}...\n")

        try:
            operations = client.get_transactions(filter_date_from=date_from, filter_date_to=date_to)
            self.update_results(f"Successfully fetched {len(operations)} operations.\n\n")
        except Exception as e:
            self.update_results(f"Failed to fetch transactions: {e}\n")
            self.reset_button()
            return

        self.update_results("Calculating financial metrics...\n")
        financials = calculate_financials(operations)

        report = "--- Financial Report ---\n\n"
        for key, value in financials.items():
            formatted_key = key.replace('_', ' ').title()
            if isinstance(value, float):
                report += f"{formatted_key:<35}: {value:,.2f} ₽\n"
            else:
                report += f"{formatted_key:<35}: {value}\n"
        report += "\n------------------------\n"

        self.update_results(report)
        self.reset_button()

    def update_results(self, text):
        # Use tkinter's after method to safely update GUI from thread
        self.after(0, self._append_text, text)

    def _append_text(self, text):
        self.results_textbox.insert("end", text)
        self.results_textbox.see("end")

    def reset_button(self):
        self.after(0, lambda: self.fetch_button.configure(state="normal", text="Fetch and Analyze"))

if __name__ == "__main__":
    app = App()
    app.mainloop()
