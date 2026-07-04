import sys
import hashlib
from datetime import datetime
from database import BankDB
from analyzer import TransactionAnalyzer

class BankCLI:
    """Main Application Shell driving User Authentication, Interactions, and Layout Context."""
    
    def __init__(self):
        self.db = BankDB()
        self.current_user = None  # Holds dict containing active authenticated user properties

    def _hash_password(self, password: str) -> str:
        """Hashes raw user input via SHA-256 for basic database credential processing."""
        return hashlib.sha256(password.encode()).hexdigest()

    def clear_screen(self):
        """Cross-platform ANSI-friendly divider line helper."""
        print("\n" + "=" * 50 + "\n")

    def run(self):
        """Primary orchestration event loop controlling root presentation states."""
        while True:
            if not self.current_user:
                self.auth_menu()
            else:
                self.main_menu()

    # --- CLI Menus ---
    def auth_menu(self):
        print("=== BANK TRANSACTION ANALYZER CLI ===")
        print("1. Login")
        print("2. Register New Account")
        print("3. Exit Application")
        choice = input("Select an option (1-3): ").strip()

        if choice == "1":
            self.handle_login()
        elif choice == "2":
            self.handle_registration()
        elif choice == "3":
            print("\nExiting. Thank you for utilizing the Bank Transaction Analyzer CLI!")
            sys.exit(0)
        else:
            print("\n[Invalid Selection] Please choose a numeric menu option.")
            self.clear_screen()

    def main_menu(self):
        print(f"=== DASHBOARD (User: {self.current_user['username']}) ===")
        print("1. Log a Transaction")
        print("2. View Filtered Transaction Records")
        print("3. Run Financial Metrics Summary Report")
        print("4. Check High-Value Spending Risk Alerts")
        print("5. Logout Account")
        choice = input("Select an option (1-5): ").strip()

        if choice == "1":
            self.handle_log_transaction()
        elif choice == "2":
            self.handle_view_transactions()
        elif choice == "3":
            self.handle_summary_report()
        elif choice == "4":
            self.handle_risk_alerts()
        elif choice == "5":
            print(f"\nUser '{self.current_user['username']}' logged out safely.")
            self.current_user = None
            self.clear_screen()
        else:
            print("\n[Invalid Selection] Please choose a numeric menu option.")
            self.clear_screen()

    # --- Action Handlers ---
    def handle_registration(self):
        print("\n--- Create Account ---")
        username = input("Enter new username: ").strip()
        password = input("Enter password: ").strip()

        if not username or not password:
            print("[Validation Error] Credentials fields cannot be empty.")
            return

        hashed_pw = self._hash_password(password)
        if self.db.create_user(username, hashed_pw):
            print(f"[Success] Account created successfully for user: {username}!")
        else:
            print("[Error] System failed to register user. Username may already be taken.")
        self.clear_screen()

    def handle_login(self):
        print("\n--- User Access Security Clearance ---")
        username = input("Username: ").strip()
        password = input("Password: ").strip()

        user_data = self.db.get_user(username)
        if user_data and user_data[2] == self._hash_password(password):
            self.current_user = {"id": user_data[0], "username": user_data[1]}
            print(f"\n[Access Granted] Welcome back, {username}!")
        else:
            print("\n[Access Denied] Invalid username or password authentication match.")
        self.clear_screen()

    def handle_log_transaction(self):
        print("\n--- New Entry Ledger Record Entry ---")
        
        # Get Transaction Date
        date_input = input("Enter transaction date (YYYY-MM-DD) or press Enter for [Today]: ").strip()
        if not date_input:
            date_input = datetime.today().strftime('%Y-%m-%d')
        else:
            try:
                datetime.strptime(date_input, '%Y-%m-%d')
            except ValueError:
                print("[Validation Error] String does not match required YYYY-MM-DD convention standard.")
                return

        # Get Type
        t_type = input("Transaction Type (Income / Expense): ").strip().lower()
        if t_type not in ['income', 'expense']:
            print("[Validation Error] Invalid asset type constraint format specified.")
            return

        # Get Amount
        try:
            amount = float(input("Enter value amount ($ currency units): ").strip())
            if amount <= 0:
                raise ValueError
        except ValueError:
            print("[Validation Error] Amount parameters must be greater than zero.")
            return

        category = input("Enter dynamic grouping categorization category (e.g., Food, Salary, Utilities): ").strip()
        desc = input("Add short entry reference description notes (Optional): ").strip()

        if self.db.log_transaction(self.current_user['id'], date_input, t_type, amount, category, desc):
            print("[Success] Record permanently tracked inside application registry data arrays.")
        self.clear_screen()

    def handle_view_transactions(self):
        print("\n--- Filter Ledger History Logs ---")
        cat_filter = input("Filter by explicit category string keyword match (Or Leave blank to clear): ").strip()
        type_filter = input("Filter by operational structural type (Income / Expense) (Or Leave blank): ").strip()
        
        records = self.db.get_transactions(
            self.current_user['id'], 
            category=cat_filter if cat_filter else None, 
            t_type=type_filter if type_filter else None
        )
        
        if not records:
            print("\nNo tracking entities match filter definitions.")
            return
            
        print(f"\nFound {len(records)} matching records:")
        print(f"{'Date':<12} | {'Type':<8} | {'Amount':<10} | {'Category':<15} | {'Description'}")
        print("-" * 70)
        for r in records:
            print(f"{r['date']:<12} | {r['type'].upper():<8} | ${r['amount']:<9.2f} | {r['category']:<15} | {r['description'] or ''}")
        self.clear_screen()

    def handle_summary_report(self):
        print("\n--- Analytical Aggregate Insights Summary Report ---")
        all_tx = self.db.get_transactions(self.current_user['id'])
        
        if not all_tx:
            print("No historic ledger metrics data structures exist to map algorithms out against.")
            return
            
        totals = TransactionAnalyzer.calculate_totals(all_tx)
        print(f"Aggregate Overall Total Realized Inflows: ${totals['total_income']:.2f}")
        print(f"Aggregate Overall Total Realized Outflows: ${totals['total_expense']:.2f}")
        print(f"Calculated Operating Surplus/Savings Margin: ${totals['net_savings']:.2f}")
        
        print("\n--- Category Spending Distribution Profiles ---")
        raw_expense_sums = self.db.get_category_summary(self.current_user['id'], t_type="expense")
        processed_distributions = TransactionAnalyzer.identify_top_expense_categories(raw_expense_sums)
        
        if not processed_distributions:
            print("No active expense allocation distributions profiles detected.")
        for item in processed_distributions:
            print(f" -> Category [{item['category'].capitalize()}]: Total Spend: ${item['amount']:.2f} ({item['percentage']}%)")
        self.clear_screen()

    def handle_risk_alerts(self):
        print("\n--- Security Flag Analysis Threshold Review ---")
        try:
            threshold_input = input("Enter high-value monitoring floor amount limits filter threshold [$1000.00 standard default]: ").strip()
            threshold = float(threshold_input) if threshold_input else 1000.0
        except ValueError:
            print("[Validation Error] Parsing custom boundary tracking condition values failed.")
            return

        high_val_tx = self.db.get_high_value_alerts(self.current_user['id'], threshold)
        if not high_val_tx:
            print(f"[Clear Status] No transaction lines matched or crossed tracking bounds thresholds (>= ${threshold:.2f}).")
            return

        print(f"\n[ALERT] Detected {len(high_val_tx)} instances matching search bounds threshold triggers:")
        for tx in high_val_tx:
            print(f" -> CRITICAL: [{tx['date']}] {tx['type'].upper()} item flagged of ${tx['amount']:.2f} placed under category [{tx['category']}]")
        self.clear_screen()


if __name__ == "__main__":
    app = BankCLI()
    try:
        app.run()
    except KeyboardInterrupt:
        print("\nSystem process tracking routines explicitly terminated via user keyboard input sequence commands.")
        sys.exit(0)