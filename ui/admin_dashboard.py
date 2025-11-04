import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from datetime import datetime
from backend.reports import get_daily_stats, get_monthly_stats
from backend.charges import get_charges_by_month, add_charge
from backend.database import get_connection

class AdminDashboard(ttk.Frame):
    def __init__(self, master, *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        self.pack(fill=BOTH, expand=TRUE, padx=30, pady=30)

        self.current_month = datetime.now().month
        self.current_year = datetime.now().year
        self.today = datetime.now().strftime("%Y-%m-%d")

        # ---------------- STYLES ----------------
        style = ttk.Style()
        style.configure("Card.TFrame", background="white", relief="flat", borderwidth=1)
        style.configure("CardTitle.TLabel", font=("Segoe UI", 14, "bold"))
        style.configure("CardValue.TLabel", font=("Segoe UI", 22, "bold"))
        style.configure("Big.TButton", font=("Segoe UI", 13, "bold"), padding=(15, 10))

        # ---------------- HEADER ----------------
        ttk.Label(self, text="🛠️ Admin Dashboard", font=("Segoe UI", 22, "bold"), bootstyle=WARNING).pack(anchor="w", pady=(0, 20))

        main_container = ttk.Frame(self)
        main_container.pack(fill=BOTH, expand=TRUE)

        # ---------------- TOP CARDS ----------------
        self.stats_container = ttk.Frame(main_container)
        self.stats_container.pack(fill=X, pady=(0, 25))
        self.update_stats_cards()

        # ---------------- CHARGES SECTION ----------------
        charges_header = ttk.Frame(main_container)
        charges_header.pack(fill=X, pady=(0, 10))
        ttk.Label(charges_header, text="💰 Charges du mois", font=("Segoe UI", 16, "bold"), bootstyle=PRIMARY).pack(side=LEFT)
        ttk.Button(charges_header, text="➕ Ajouter charge", bootstyle="danger", command=self.open_add_charge).pack(side=RIGHT)

        charges_frame = ttk.Frame(main_container)
        charges_frame.pack(fill=BOTH, expand=TRUE)

        self.canvas = ttk.Canvas(charges_frame, height=300)
        self.scrollbar = ttk.Scrollbar(charges_frame, orient=VERTICAL, command=self.canvas.yview)
        self.scrollable_frame = ttk.Frame(self.canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.pack(side=LEFT, fill=BOTH, expand=TRUE)
        self.scrollbar.pack(side=RIGHT, fill=Y)

        self.update_charges_list()

        # ---------------- FOOTER ----------------
        footer = ttk.Frame(main_container)
        footer.pack(fill=X, pady=(20, 0))
        ttk.Button(footer, text="🔄 Actualiser", bootstyle="secondary-outline", width=15, command=self.refresh_dashboard).pack(side=RIGHT)

    # ---------------- STATS CARDS ----------------
    def update_stats_cards(self):
        for widget in self.stats_container.winfo_children():
            widget.destroy()

        # Daily stats
        daily = get_daily_stats(self.today)
        # Monthly stats
        monthly = get_monthly_stats(self.current_year, self.current_month)

        # Today's revenue card
        today_card = ttk.Frame(self.stats_container, style="Card.TFrame", padding=30)
        today_card.pack(side=LEFT, fill=BOTH, expand=TRUE, padx=(0, 15))
        ttk.Label(today_card, text="Revenus Aujourd'hui", style="CardTitle.TLabel").pack(anchor="w")
        ttk.Label(today_card, text=f"TND {daily['revenue']:.2f} ({daily['num_sales']} ventes)", style="CardValue.TLabel", bootstyle=SUCCESS).pack(anchor="w", pady=(10, 0))

        # Monthly revenue card
        month_card = ttk.Frame(self.stats_container, style="Card.TFrame", padding=30)
        month_card.pack(side=LEFT, fill=BOTH, expand=TRUE, padx=(15, 15))
        ttk.Label(month_card, text="Revenus du mois", style="CardTitle.TLabel").pack(anchor="w")
        ttk.Label(month_card, text=f"TND {monthly['revenue']:.2f}", style="CardValue.TLabel", bootstyle=INFO).pack(anchor="w", pady=(10, 0))

        # Net profit card
        profit_card = ttk.Frame(self.stats_container, style="Card.TFrame", padding=30)
        profit_card.pack(side=LEFT, fill=BOTH, expand=TRUE, padx=(15, 0))
        ttk.Label(profit_card, text="Profit Net", style="CardTitle.TLabel").pack(anchor="w")
        ttk.Label(profit_card, text=f"TND {monthly['net_profit']:.2f}", style="CardValue.TLabel", bootstyle=PRIMARY).pack(anchor="w", pady=(10, 0))

        # Total charges card
        charges_card = ttk.Frame(self.stats_container, style="Card.TFrame", padding=30)
        charges_card.pack(side=LEFT, fill=BOTH, expand=TRUE, padx=(15, 0))
        ttk.Label(charges_card, text="Charges du mois", style="CardTitle.TLabel").pack(anchor="w")
        ttk.Label(charges_card, text=f"TND {monthly['charges']:.2f}", style="CardValue.TLabel", bootstyle=DANGER).pack(anchor="w", pady=(10, 0))

    # ---------------- CHARGES LIST ----------------
    def update_charges_list(self):
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        charges = get_charges_by_month(self.current_year, self.current_month)
        if not charges:
            ttk.Label(self.scrollable_frame, text="Aucune charge pour ce mois.", font=("Segoe UI", 12), bootstyle=SECONDARY).pack(pady=20)
            return

        for c in charges:
            charge_frame = ttk.Frame(self.scrollable_frame, padding=10, bootstyle="light")
            charge_frame.pack(fill=X, pady=5)

            ttk.Label(charge_frame, text=f"{c[1]} - TND {c[2]:.2f}", font=("Segoe UI", 11)).pack(side=LEFT)

            # Edit button
            ttk.Button(charge_frame, text="✏️", bootstyle="info-outline", width=5,
                       command=lambda charge=c: self.edit_charge(charge)).pack(side=RIGHT, padx=5)
            # Delete button
            ttk.Button(charge_frame, text="🗑️", bootstyle="danger-outline", width=5,
                       command=lambda charge=c: self.delete_charge(charge)).pack(side=RIGHT)

    # ---------------- ADD / EDIT CHARGE ----------------
    def open_add_charge(self):
        self._open_charge_popup()

    def edit_charge(self, charge):
        self._open_charge_popup(charge)

    def _open_charge_popup(self, charge=None):
        top = ttk.Toplevel(self)
        top.title("Ajouter / Modifier charge")
        top.geometry("300x200")

        ttk.Label(top, text="Description:", font=("Segoe UI", 12)).pack(pady=(15,5))
        desc_entry = ttk.Entry(top)
        desc_entry.pack(pady=5, fill=X, padx=15)
        ttk.Label(top, text="Montant (TND):", font=("Segoe UI", 12)).pack(pady=(10,5))
        amount_entry = ttk.Entry(top)
        amount_entry.pack(pady=5, fill=X, padx=15)

        if charge:
            desc_entry.insert(0, charge[1])
            amount_entry.insert(0, str(charge[2]))

        def save():
            description = desc_entry.get()
            try:
                amount = float(amount_entry.get())
                conn = get_connection()
                cursor = conn.cursor()
                if charge:  # update
                    cursor.execute("UPDATE charges SET description=?, amount=? WHERE id=?", (description, amount, charge[0]))
                else:  # add new
                    cursor.execute("INSERT INTO charges (description, amount) VALUES (?, ?)", (description, amount))
                conn.commit()
                conn.close()
                top.destroy()
                self.update_charges_list()
                self.update_stats_cards()
            except ValueError:
                ttk.Label(top, text="Montant invalide!", bootstyle=DANGER).pack(pady=5)

        ttk.Button(top, text="Enregistrer", bootstyle=SUCCESS, command=save).pack(pady=15)

    # ---------------- DELETE CHARGE ----------------
    def delete_charge(self, charge):
        confirm = ttk.messagebox.askyesno("Confirmer", f"Supprimer la charge: {charge[1]} ?")
        if confirm:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM charges WHERE id=?", (charge[0],))
            conn.commit()
            conn.close()
            self.update_charges_list()
            self.update_stats_cards()

    # ---------------- REFRESH ----------------
    def refresh_dashboard(self):
        self.destroy()
        AdminDashboard(self.master)
