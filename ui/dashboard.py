import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from datetime import datetime
from backend.reports import get_daily_stats, get_todays_sales, get_monthly_stats
from backend.charges import add_charge

ADMIN_PASSWORD = "test"  # simple password


class Dashboard(ttk.Frame):
    def __init__(self, master, *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        self.pack(fill=BOTH, expand=TRUE, padx=30, pady=30)

        # ---------------- STYLES ----------------
        style = ttk.Style()
        style.configure("Card.TFrame", background="white", relief="flat", borderwidth=1)
        style.configure("CardTitle.TLabel", font=("Segoe UI", 14, "bold"))
        style.configure("CardValue.TLabel", font=("Segoe UI", 26, "bold"))
        style.configure("Big.TButton", font=("Segoe UI", 15, "bold"), padding=(20, 15))

        # ---------------- HEADER ----------------
        ttk.Label(
            self,
            text="📊 Tableau de Bord",
            font=("Segoe UI", 22, "bold"),
            bootstyle=PRIMARY
        ).pack(anchor="w", pady=(0, 25))

        main_container = ttk.Frame(self)
        main_container.pack(fill=BOTH, expand=TRUE)

        # ---------------- LARGE BUTTONS ON TOP ----------------
        button_frame = ttk.Frame(main_container)
        button_frame.pack(fill=X, pady=(0, 35))

        sale_btn = ttk.Button(
            button_frame,
            text="🛍️  Faire une Vente",
            bootstyle="success",
            width=25,
            style="Big.TButton",
            command=self.open_sale_page
        )
        sale_btn.pack(side=LEFT, fill=X, expand=TRUE, padx=(0, 20), ipady=10)

        stock_btn = ttk.Button(
            button_frame,
            text="📦  Gestion du Stock",
            bootstyle="primary-outline",
            width=25,
            style="Big.TButton",
            command=self.open_stock_management
        )
        stock_btn.pack(side=LEFT, fill=X, expand=TRUE, padx=(20, 20), ipady=10)

        admin_btn = ttk.Button(
            button_frame,
            text="🛠️  Admin Space",
            bootstyle="warning-outline",
            width=25,
            style="Big.TButton",
            command=self.open_admin_login
        )
        admin_btn.pack(side=LEFT, fill=X, expand=TRUE, ipady=10)

        # ---------------- TOP STAT CARDS ----------------
        stats_container = ttk.Frame(main_container)
        stats_container.pack(fill=X, pady=(0, 25))

        today = datetime.now().strftime("%Y-%m-%d")
        daily_stats = get_daily_stats(today)
        today_revenue = daily_stats["revenue"]
        today_orders = daily_stats["num_sales"]

        # Revenue Card
        revenue_card = ttk.Frame(stats_container, style="Card.TFrame", padding=35)
        revenue_card.pack(side=LEFT, fill=BOTH, expand=TRUE, padx=(0, 20))
        ttk.Label(revenue_card, text="Revenus d'aujourd'hui", style="CardTitle.TLabel").pack(anchor="w")
        ttk.Label(revenue_card, text=f"TND {today_revenue:.2f}", style="CardValue.TLabel", bootstyle=SUCCESS).pack(anchor="w", pady=(10, 0))

        # Orders Card
        orders_card = ttk.Frame(stats_container, style="Card.TFrame", padding=35)
        orders_card.pack(side=LEFT, fill=BOTH, expand=TRUE, padx=(20, 0))
        ttk.Label(orders_card, text="Articles Vendus Aujourd'hui", style="CardTitle.TLabel").pack(anchor="w")
        ttk.Label(orders_card, text=str(today_orders), style="CardValue.TLabel", bootstyle=INFO).pack(anchor="w", pady=(10, 0))

        # ---------------- SALES LIST ----------------
        ttk.Label(
            main_container,
            text="🧾 Ventes d’aujourd’hui",
            font=("Segoe UI", 18, "bold"),
            bootstyle=PRIMARY
        ).pack(anchor='w', pady=(10, 15))

        sales_frame = ttk.Frame(main_container)
        sales_frame.pack(fill=BOTH, expand=TRUE)

        canvas = ttk.Canvas(sales_frame, height=400)
        scrollbar = ttk.Scrollbar(sales_frame, orient=VERTICAL, command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side=LEFT, fill=BOTH, expand=TRUE)
        scrollbar.pack(side=RIGHT, fill=Y)

        sales = get_todays_sales(today)

        if not sales:
            ttk.Label(
                scrollable_frame,
                text="Aucune vente pour aujourd’hui.",
                font=("Segoe UI", 12),
                bootstyle=SECONDARY
            ).pack(pady=25)
        else:
            for sale in sales:
                sale_card = ttk.Frame(scrollable_frame, padding=18, bootstyle="light")
                sale_card.pack(fill=X, pady=10)

                ttk.Label(sale_card, text=f"🧾 Vente ID: {sale['id']}", font=("Segoe UI", 11, "bold")).pack(anchor="w")
                ttk.Label(
                    sale_card,
                    text=f"🕒 {sale['timestamp']}  |  Produits: {sale['product_count']}  |  Total: {sale['total']:.2f} TND",
                    font=("Segoe UI", 10)
                ).pack(anchor="w", pady=(3, 6))

                product_list = ", ".join([f"{p['name']} (x{p['quantity']})" for p in sale['products']])
                ttk.Label(sale_card, text=product_list, font=("Segoe UI", 10, "italic"), bootstyle=SECONDARY).pack(anchor="w", pady=(0, 10))

                ttk.Button(
                    sale_card,
                    text="👁️  Voir les détails",
                    bootstyle="info-outline",
                    width=18,
                    command=lambda s=sale: self.view_sale_details(s)
                ).pack(anchor="e")

        # ---------------- FOOTER ----------------
        footer = ttk.Frame(main_container)
        footer.pack(fill=X, pady=(25, 0))
        ttk.Button(footer, text="🔄 Actualiser", bootstyle="secondary-outline", width=15, command=self.refresh_dashboard).pack(side=RIGHT)
        ttk.Label(footer, text="Actualisation automatique toutes les 5 minutes", font=("Segoe UI", 10), bootstyle=SECONDARY).pack(side=RIGHT, padx=(0, 10))

        self.after(300000, self.refresh_dashboard)

    # ---------------- ADMIN LOGIN WITH REDIRECT ----------------
    def open_admin_login(self):
        login_window = ttk.Toplevel(self)
        login_window.title("Admin Login")
        login_window.geometry("300x150")

        ttk.Label(login_window, text="Mot de passe Admin:", font=("Segoe UI", 12)).pack(pady=10)
        password_entry = ttk.Entry(login_window, show="*")
        password_entry.pack(pady=5)

        def check_password():
            if password_entry.get() == ADMIN_PASSWORD:
                login_window.destroy()
                self.redirect_to_admin()
            else:
                ttk.Label(login_window, text="Mot de passe incorrect!", bootstyle=DANGER).pack(pady=5)

        ttk.Button(login_window, text="Valider", bootstyle="success", command=check_password).pack(pady=10)

    # ---------------- REDIRECT TO ADMIN DASHBOARD ----------------
    def redirect_to_admin(self):
        self.destroy()
        from ui.admin_dashboard import AdminDashboard
        AdminDashboard(self.master)  # now the admin dashboard takes over the main window

    # ---------------- METHODS ----------------
    def view_sale_details(self, sale):
        top = ttk.Toplevel(self)
        top.title(f"Détails de la vente #{sale['id']}")
        top.geometry("420x320")

        ttk.Label(top, text=f"🧾 Vente #{sale['id']}", font=("Segoe UI", 14, "bold")).pack(pady=(10, 5))
        ttk.Label(top, text=f"Heure: {sale['timestamp']}", font=("Segoe UI", 11)).pack()
        ttk.Separator(top).pack(fill=X, pady=10)

        for p in sale['products']:
            ttk.Label(top, text=f"{p['name']} (x{p['quantity']}) - {p['price']:.2f} TND", font=("Segoe UI", 11)).pack(anchor="w", padx=20)

        ttk.Separator(top).pack(fill=X, pady=10)
        ttk.Label(top, text=f"Total: {sale['total']:.2f} TND", font=("Segoe UI", 12, "bold")).pack(pady=10)

    def refresh_dashboard(self):
        self.destroy()
        Dashboard(self.master)

    def open_sale_page(self):
        self.destroy()
        from ui.sales import SalePage
        SalePage(self.master)

    def open_stock_management(self):
        self.destroy()
        from ui.stock import StockManagement
        StockManagement(self.master)
