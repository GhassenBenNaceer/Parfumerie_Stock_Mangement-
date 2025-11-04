import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
from backend.products import list_all_products, delete_product

SECONDARY = "secondary"
DANGER = "danger"
SUCCESS = "success"
LIGHT = "light"
WARNING = "warning"
INFO = "info"

class StockManagement(ttk.Frame):
    def __init__(self, master, *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        self.pack(fill=BOTH, expand=TRUE)
        
        # State variables
        self.products = []
        self.filtered_products = []
        self.current_filter = "all"
        
        # Build UI
        self._build_navigation()
        self._build_content()
        
        # Load initial data
        self.refresh_products()
    
    # ---------- UI Building Methods ----------
    def _build_navigation(self):
        """Build top navigation bar"""
        nav_bar = ttk.Frame(self)
        nav_bar.pack(fill=X, padx=50, pady=(30, 0))
        
        ttk.Button(
            nav_bar, 
            text="←", 
            bootstyle="link", 
            command=self.back_to_dashboard, 
            width=3
        ).pack(side=LEFT)
        
        ttk.Label(
            nav_bar, 
            text="Inventaire", 
            font=("Segoe UI", 13), 
            bootstyle=SECONDARY
        ).pack(side=LEFT, padx=15)
    
    def _build_content(self):
        """Build main content area"""
        content_wrapper = ttk.Frame(self)
        content_wrapper.pack(fill=BOTH, expand=TRUE, padx=50, pady=40)
        self._build_header(content_wrapper)
        self._build_filter_bar(content_wrapper)
        self._build_table(content_wrapper)
    
    def _build_header(self, parent):
        """Build header section with title and add button"""
        header_section = ttk.Frame(parent)
        header_section.pack(fill=X, pady=(0, 40))
        
        # Title
        title_frame = ttk.Frame(header_section)
        title_frame.pack(side=LEFT)
        ttk.Label(
            title_frame, 
            text="Gestion du Stock", 
            font=("Segoe UI", 42, "bold"), 
            bootstyle=PRIMARY
        ).pack(anchor='w')
        self.product_count_label = ttk.Label(
            title_frame, 
            text="0 produits en stock", 
            font=("Segoe UI", 14), 
            bootstyle=SECONDARY
        )
        self.product_count_label.pack(anchor='w', pady=(5, 0))
        # Add Product Button
        ttk.Button(
            header_section, 
            text="+ Ajouter un produit", 
            bootstyle=SUCCESS, 
            command=self.open_new_item_form, 
            width=15
        ).pack(side=RIGHT, ipady=12)
    
    def _build_filter_bar(self, parent):
        """Build search and filter controls"""
        filter_bar = ttk.Frame(parent)
        filter_bar.pack(fill=X, pady=(0, 30))
        
        # Search
        search_frame = ttk.Frame(filter_bar, bootstyle=LIGHT)
        search_frame.pack(side=LEFT, fill=X, expand=TRUE, padx=(0, 15))


        self.search_var = ttk.StringVar()
        self.search_var.trace_add('write', lambda *args: self.apply_filters())

        self.search_entry = ttk.Entry(
            search_frame,
            textvariable=self.search_var,
            font=("Segoe UI", 12),
            bootstyle=LIGHT
        )
        self.search_entry.pack(side=LEFT, fill=X, expand=TRUE, ipady=10, padx=3, pady=3)
        
        ttk.Button(
            search_frame, 
            text="🔍", 
            bootstyle=LIGHT, 
            width=5,
            command=self.apply_filters
        ).pack(side=RIGHT, ipady=8, padx=3, pady=3)
        
        # Filter Buttons
        self.filter_buttons = {}
        filters = [
            ("Tous", "all", "primary-outline"),
            ("Stock faible", "low_stock", "warning-outline"),
            ("Rupture", "out_of_stock", "danger-outline")
        ]
        for text, filter_key, style in filters:
            btn = ttk.Button(
                filter_bar, 
                text=text, 
                bootstyle=style, 
                width=12,
                command=lambda k=filter_key: self.set_filter(k)
            )
            btn.pack(side=LEFT, padx=(0, 8), ipady=8)
            self.filter_buttons[filter_key] = btn
    
    def _build_table(self, parent):
        """Build products table with scrolling and aligned headers/data"""
        table_container = ttk.Frame(parent)
        table_container.pack(fill=BOTH, expand=TRUE)

        # Scrollable Products Area
        canvas_frame = ttk.Frame(table_container)
        canvas_frame.pack(fill=BOTH, expand=TRUE)
        self.canvas = ttk.Canvas(canvas_frame, highlightthickness=0)
        scrollbar = ttk.Scrollbar(canvas_frame, orient=VERTICAL, command=self.canvas.yview)
        self.scrollable_frame = ttk.Frame(self.canvas)
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        self.canvas.bind('<Configure>', self._on_canvas_configure)
        self.canvas.pack(side=LEFT, fill=BOTH, expand=TRUE)
        scrollbar.pack(side=RIGHT, fill=Y)

        # Table Header and column config (French)
        self.headers_data = [
            ("Référence", 12),
            ("Nom du produit", 25),
            ("Marque", 18),
            ("Taille", 10),
            ("Stock", 10),
            ("Prix", 12),
            ("Actions", 13)
        ]
        for col_index, (header, weight) in enumerate(self.headers_data):
            ttk.Label(
                self.scrollable_frame,
                text=header,
                font=("Segoe UI", 10, "bold"),
                bootstyle=SECONDARY,
                anchor="w"
            ).grid(row=0, column=col_index, sticky="nsew", padx=(5, 10), pady=(8, 8))
            self.scrollable_frame.columnconfigure(col_index, weight=weight, minsize=50)

        # Bind mouse wheel
        self._bind_mouse_wheel()
    
    # ---------- Event Handlers ----------
    def _on_canvas_configure(self, event):
        """Handle canvas resize"""
        self.canvas.itemconfig(self.canvas_window, width=event.width)
    
    def _bind_mouse_wheel(self):
        """Bind mouse wheel scrolling"""
        def _on_mousewheel(event):
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        self.canvas.bind_all("<MouseWheel>", _on_mousewheel)

    # No placeholder logic needed for search entry
    
    def _on_search_focus_out(self, event):
        """Restore placeholder text if empty"""
        if not self.search_entry.get():
            self.search_entry.insert(0, "Search products...")
            self.search_entry.config(foreground='gray')
    
    # ---------- Data Management ----------
    def refresh_products(self):
        """Reload products from database"""
        self.products = list_all_products()
        self.apply_filters()
    
    def apply_filters(self):
        """Apply current search and filter to products"""
        # Get search term
        search_term = self.search_var.get().lower()
        if search_term == "search products...":
            search_term = ""
        
        # Filter products
        self.filtered_products = []
        for product in self.products:
            id, ref, name, brand, size, buying_price, selling_price, stock, barcode = product
            
            # Apply filter
            if self.current_filter == "low_stock" and stock >= 10:
                continue
            elif self.current_filter == "out_of_stock" and stock > 0:
                continue
            
            # Apply search
            if search_term:
                searchable = f"{ref} {name} {brand} {size}".lower()
                if search_term not in searchable:
                    continue
            
            self.filtered_products.append(product)
        
        # Update UI
        self.load_products()
        self._update_product_count()
    
    def set_filter(self, filter_key):
        """Set active filter"""
        self.current_filter = filter_key
        
        # Update button styles
        for key, btn in self.filter_buttons.items():
            if key == filter_key:
                style = btn.cget("bootstyle").replace("-outline", "")
            else:
                style = btn.cget("bootstyle")
                if "-outline" not in style:
                    style += "-outline"
            btn.configure(bootstyle=style)
        
        self.apply_filters()
    
    def _update_product_count(self):
        """Update product count label"""
        total = len(self.products)
        filtered = len(self.filtered_products)
        if filtered == total:
            text = f"{total} produit{'s' if total != 1 else ''} en stock"
        else:
            text = f"Affichage de {filtered} sur {total} produit{'s' if total != 1 else ''}"
        self.product_count_label.configure(text=text)
    
    # ---------- UI Rendering ----------
    def load_products(self):
        """Render filtered products in table, aligned with header"""
        # Remove all widgets except the header row (row=0)
        for widget in self.scrollable_frame.winfo_children():
            info = widget.grid_info()
            if info.get('row', 0) != 0:
                widget.destroy()

        # Show empty state
        if not self.filtered_products:
            self._render_empty_state()
            return

        # Render products (start from row=1)
        for idx, product in enumerate(self.filtered_products):
            self._render_product_row(product, idx+1)
    
    def _render_empty_state(self):
        """Render empty state message"""
        empty_frame = ttk.Frame(self.scrollable_frame)
        empty_frame.grid(row=1, column=0, columnspan=7, sticky="nsew", pady=100)
        if not self.products:
            icon = "📦"
            title = "Aucun produit"
            subtitle = "Commencez par ajouter votre premier produit"
        else:
            icon = "🔍"
            title = "Aucun produit trouvé"
            subtitle = "Essayez de modifier votre recherche ou vos filtres"
        ttk.Label(
            empty_frame, 
            text=icon, 
            font=("Segoe UI", 72), 
            bootstyle=SECONDARY
        ).grid(row=0, column=0, pady=(0, 20), sticky="nsew")
        ttk.Label(
            empty_frame, 
            text=title, 
            font=("Segoe UI", 20), 
            bootstyle=SECONDARY
        ).grid(row=1, column=0, sticky="nsew")
        ttk.Label(
            empty_frame, 
            text=subtitle, 
            font=("Segoe UI", 12), 
            bootstyle=SECONDARY
        ).grid(row=2, column=0, pady=(5, 0), sticky="nsew")
    
    def _render_product_row(self, product, row):
        """Render a single product row, aligned with header"""
        id, ref, name, brand, size, buying_price, selling_price, stock, barcode = product

        # Reference
        ttk.Label(
            self.scrollable_frame,
            text=ref,
            font=("Segoe UI", 11),
            bootstyle=PRIMARY,
            anchor="w"
        ).grid(row=row, column=0, sticky="nsew", padx=5, pady=4)

        # Product Name
        ttk.Label(
            self.scrollable_frame,
            text=name,
            font=("Segoe UI", 11, "bold"),
            bootstyle=PRIMARY,
            anchor="w"
        ).grid(row=row, column=1, sticky="nsew", padx=5, pady=4)

        # Brand
        ttk.Label(
            self.scrollable_frame,
            text=brand or "N/A",
            font=("Segoe UI", 11),
            bootstyle=SECONDARY,
            anchor="w"
        ).grid(row=row, column=2, sticky="nsew", padx=5, pady=4)

        # Size
        ttk.Label(
            self.scrollable_frame,
            text=size or "N/A",
            font=("Segoe UI", 11),
            bootstyle=SECONDARY,
            anchor="w"
        ).grid(row=row, column=3, sticky="nsew", padx=5, pady=4)

        # Stock with color coding
        stock_style = DANGER if stock < 10 else (WARNING if stock < 50 else SUCCESS)
        ttk.Label(
            self.scrollable_frame,
            text=f" {stock} ",
            font=("Segoe UI", 10, "bold"),
            bootstyle=stock_style,
            anchor="w"
        ).grid(row=row, column=4, sticky="nsew", padx=5, pady=4)

        # Price
        ttk.Label(
            self.scrollable_frame,
            text=f"{selling_price:.2f} TND",
            font=("Segoe UI", 11, "bold"),
            bootstyle=SUCCESS,
            anchor="w"
        ).grid(row=row, column=5, sticky="nsew", padx=5, pady=4)

        # Actions
        actions_frame = ttk.Frame(self.scrollable_frame)
        actions_frame.grid(row=row, column=6, sticky="nsew", padx=5, pady=4)
        edit_btn = ttk.Button(
            actions_frame,
            text="Modifier",
            bootstyle="info-outline",
            command=lambda p=product: self.edit_product(p),
            width=8
        )
        edit_btn.grid(row=0, column=0, padx=(0, 8), pady=0, sticky="nsew")
        delete_btn = ttk.Button(
            actions_frame,
            text="Supprimer",
            bootstyle="danger-outline",
            command=lambda r=ref: self.delete_product(r),
            width=8
        )
        delete_btn.grid(row=0, column=1, padx=0, pady=0, sticky="nsew")
    
    # ---------- Product Actions ----------
    def edit_product(self, product):
        """Open product edit form"""
        from ui.product_form import ProductForm
        self.destroy()
        ProductForm(self.master, product=product)
    
    def open_new_item_form(self):
        """Open new product form"""
        from ui.product_form import ProductForm
        self.destroy()
        ProductForm(self.master)
    
    def delete_product(self, ref):
        """Delete a product after confirmation"""
        result = messagebox.askyesno(
            "Confirmer la suppression", 
            f"Êtes-vous sûr de vouloir supprimer le produit {ref} ?\n\nCette action est irréversible.", 
            icon='warning'
        )
        if result:
            try:
                delete_product(ref)
                self.refresh_products()
                messagebox.showinfo("Succès", f"Produit {ref} supprimé avec succès !")
            except Exception as e:
                messagebox.showerror("Erreur", f"Impossible de supprimer le produit : {str(e)}")
    
    def back_to_dashboard(self):
        """Navigate back to dashboard"""
        self.destroy()
        from ui.dashboard import Dashboard
        Dashboard(self.master)