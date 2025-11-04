import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from backend.sales import add_sale
from backend.products import get_product_by_ref
from tkinter import messagebox
from datetime import datetime

class SalePage(ttk.Frame):
    def __init__(self, master, *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        self.pack(fill=BOTH, expand=TRUE)
        
        # Shopping cart items: {ref: {'product': product_data, 'quantity': int}}
        self.cart = {}
        self.current_product = None  # Store currently selected product
        
        self._build_ui()
        self.ref_entry.focus()
    
    def _build_ui(self):
        """Build the complete UI"""
        main_container = ttk.Frame(self, bootstyle=LIGHT)
        main_container.pack(fill=BOTH, expand=TRUE)
        
        # Top bar
        self._build_top_bar(main_container)

        # Split main content: left = cart (60%), right = search/product (40%)
        content = ttk.Frame(main_container)
        content.pack(fill=BOTH, expand=TRUE, padx=20, pady=20)

        # Left: Cart section (larger)
        left_panel = ttk.Frame(content)
        left_panel.pack(side=LEFT, fill=BOTH, expand=TRUE, padx=(0, 10))
        self._build_cart_section(left_panel)

        # Right: Search and product info (compact)
        right_panel = ttk.Frame(content, width=400)
        right_panel.pack(side=RIGHT, fill=BOTH, expand=FALSE, padx=(10, 0))
        right_panel.pack_propagate(False)
        self._build_search_and_product_section(right_panel)
    
    def _build_top_bar(self, parent):
        """Build modern top navigation bar"""
        top_bar = ttk.Frame(parent)
        top_bar.pack(fill=X, padx=40, pady=(25, 20))
        
        # Back button
        back_btn = ttk.Button(
            top_bar,
            text="← Tableau de bord",
            bootstyle="link",
            command=self.back_to_dashboard
        )
        back_btn.pack(side=LEFT)
        
        # Title section
        title_section = ttk.Frame(top_bar)
        title_section.pack(side=LEFT, padx=30)
        
        ttk.Label(
            title_section,
            text="Point de Vente",
            font=("Segoe UI", 20, "bold"),
            bootstyle=PRIMARY
        ).pack(side=LEFT)
        
        ttk.Label(
            title_section,
            text="💳",
            font=("Segoe UI", 20)
        ).pack(side=LEFT, padx=(10, 0))
        
        # Date and time
        date_label = ttk.Label(
            top_bar,
            text=datetime.now().strftime("%B %d, %Y • %I:%M %p"),
            font=("Segoe UI", 11),
            bootstyle=SECONDARY
        )
        date_label.pack(side=RIGHT)
    
    def _build_search_and_product_section(self, parent):
        """Build unified search and product info section"""
        # Container with subtle background
        container = ttk.Frame(parent, bootstyle=SECONDARY)
        container.pack(fill=BOTH, expand=TRUE, padx=5, pady=5)
        
        content = ttk.Frame(container)
        content.pack(fill=BOTH, expand=TRUE, padx=20, pady=20)
        
        # Header
        ttk.Label(
            content,
            text="🛍️ Ajouter des Produits",
            font=("Segoe UI", 24, "bold"),
            bootstyle=PRIMARY
        ).pack(anchor='w', pady=(0, 20))
        
        # Search bar
        search_label = ttk.Label(
            content,
            text="Rechercher un Produit",
            font=("Segoe UI", 10, "bold"),
            bootstyle=SECONDARY
        )
        search_label.pack(anchor='w', pady=(0, 5))
        
        search_frame = ttk.Frame(content)
        search_frame.pack(fill=X, pady=(0, 5))
        
        # Search icon
        ttk.Label(
            search_frame,
            text="🔍",
            font=("Segoe UI", 14)
        ).pack(side=LEFT, padx=(0, 8))
        
        self.ref_var = ttk.StringVar()
        self.ref_entry = ttk.Entry(
            search_frame,
            textvariable=self.ref_var,
            font=("Segoe UI", 12),
            bootstyle=INFO
        )
        self.ref_entry.pack(side=LEFT, fill=X, expand=TRUE, ipady=8)
        self.ref_entry.bind('<Return>', lambda e: self.search_product())
        self.ref_entry.bind('<KeyRelease>', lambda e: self.on_search_change())
        
        # Search button
        ttk.Button(
            search_frame,
            text="Rechercher",
            bootstyle=PRIMARY,
            command=self.search_product,
            width=12
        ).pack(side=LEFT, padx=(8, 0), ipady=8)
        
        # Help text
        ttk.Label(
            content,
            text="Scannez le code-barres ou saisissez la référence du produit",
            font=("Segoe UI", 9),
            bootstyle=SECONDARY
        ).pack(anchor='w', pady=(3, 0))
        
        # Divider
        ttk.Separator(content, bootstyle=SECONDARY).pack(fill=X, pady=20)
        
        # Product info panel (hidden by default)
        self.product_panel = ttk.Frame(content)
        self.product_panel.pack(fill=X, pady=(0, 0))
        
        # Product name
        self.product_name_label = ttk.Label(
            self.product_panel,
            text="",
            font=("Segoe UI", 16, "bold"),
            bootstyle=PRIMARY,
            wraplength=320
        )
        self.product_name_label.pack(anchor='w', pady=(0, 8))
        
        # Product details
        self.product_details_label = ttk.Label(
            self.product_panel,
            text="",
            font=("Segoe UI", 10),
            bootstyle=SECONDARY
        )
        self.product_details_label.pack(anchor='w', pady=(0, 8))
        
        # Price and stock row
        price_stock_frame = ttk.Frame(self.product_panel)
        price_stock_frame.pack(fill=X, pady=(0, 15))
        
        self.product_price_label = ttk.Label(
            price_stock_frame,
            text="",
            font=("Segoe UI", 14, "bold"),
            bootstyle=SUCCESS
        )
        self.product_price_label.pack(side=LEFT)
        
        self.product_stock_label = ttk.Label(
            price_stock_frame,
            text="",
            font=("Segoe UI", 10),
            bootstyle=WARNING
        )
        self.product_stock_label.pack(side=RIGHT)
        
        # Quantity controls
        qty_frame = ttk.Frame(self.product_panel)
        qty_frame.pack(fill=X, pady=(0, 15))
        
        ttk.Label(
            qty_frame,
            text="Quantité",
            font=("Segoe UI", 11, "bold"),
            bootstyle=SECONDARY
        ).pack(side=LEFT)
        
        qty_controls = ttk.Frame(qty_frame)
        qty_controls.pack(side=RIGHT)
        
        ttk.Button(
            qty_controls,
            text="−",
            bootstyle="secondary-outline",
            command=self.decrease_quantity,
            width=3
        ).pack(side=LEFT, padx=(0, 8), ipady=6)
        
        self.quantity_var = ttk.StringVar(value="1")
        qty_entry = ttk.Entry(
            qty_controls,
            textvariable=self.quantity_var,
            font=("Segoe UI", 13, "bold"),
            width=5,
            justify=CENTER,
            bootstyle=INFO
        )
        qty_entry.pack(side=LEFT, ipady=6)
        
        ttk.Button(
            qty_controls,
            text="+",
            bootstyle="secondary-outline",
            command=self.increase_quantity,
            width=3
        ).pack(side=LEFT, padx=(8, 0), ipady=6)
        
        # Add to cart button
        self.add_btn = ttk.Button(
            self.product_panel,
            text="✓ Ajouter au Panier",
            bootstyle=SUCCESS,
            command=self.add_to_cart,
            state=DISABLED
        )
        self.add_btn.pack(fill=X, ipady=12)
        
        # Initially hide product panel
        self.product_panel.pack_forget()
    
    def on_search_change(self):
        """Handle search input changes"""
        if not self.ref_var.get().strip():
            self.clear_product_display()
    
    def search_product(self):
        """Search for product by reference and instantly add/update in cart"""
        ref = self.ref_var.get().strip()
        if not ref:
            self.clear_product_display()
            return
        try:
            product = get_product_by_ref(ref)
            if product:
                # If already in cart, increment quantity by 1, else add with quantity 1
                _, ref, name, brand, size, _, price, stock, _ = product
                current_qty = self.cart.get(ref, {}).get('quantity', 0)
                if current_qty + 1 > stock:
                    messagebox.showwarning(
                        "Stock Insuffisant",
                        f"Stock insuffisant pour {name}.\nDisponible : {stock}\nDans le panier : {current_qty}"
                    )
                    return
                if ref in self.cart:
                    self.cart[ref]['quantity'] += 1
                else:
                    self.cart[ref] = {'product': product, 'quantity': 1}
                self._render_cart()
                self._update_totals()
                self.clear_product_display()
                self.ref_var.set("")
                self.ref_entry.focus()
            else:
                self.clear_product_display()
                messagebox.showwarning("Introuvable", f"Produit '{ref}' introuvable.")
        except Exception as e:
            self.clear_product_display()
            messagebox.showerror("Erreur", f"Échec de la recherche : {str(e)}")
    
    def display_product(self, product):
        """Display product information"""
        self.current_product = product
        _, ref, name, brand, size, _, price, stock, _ = product
        
        # Show product panel
        self.product_panel.pack(fill=X, pady=(0, 0))
        
        # Update labels
        self.product_name_label.config(text=name)
        self.product_details_label.config(text=f"{brand} • {size} • Ref: {ref}")
        self.product_price_label.config(text=f"{price:.2f} TND")
        
        # Stock status with color
        if stock == 0:
            self.product_stock_label.config(
                text="Rupture de Stock",
                bootstyle=DANGER
            )
            self.add_btn.state(['disabled'])
        elif stock < 10:
            self.product_stock_label.config(
                text=f"Stock Faible : {stock}",
                bootstyle=WARNING
            )
            self.add_btn.state(['!disabled'])
        else:
            self.product_stock_label.config(
                text=f"En Stock : {stock}",
                bootstyle=SUCCESS
            )
            self.add_btn.state(['!disabled'])
    
    def clear_product_display(self):
        """Clear product information display"""
        self.current_product = None
        self.product_panel.pack_forget()
        self.quantity_var.set("1")
    
    def _build_cart_section(self, parent):
        """Build shopping cart and checkout section"""
        cart_container = ttk.Frame(parent, bootstyle=SECONDARY)
        cart_container.pack(fill=BOTH, expand=TRUE, padx=5, pady=5)
        
        cart_content = ttk.Frame(cart_container)
        cart_content.pack(fill=BOTH, expand=TRUE, padx=20, pady=20)
        
        # Cart header
        cart_header = ttk.Frame(cart_content)
        cart_header.pack(fill=X, pady=(0, 20))
        
        ttk.Label(
            cart_header,
            text="🛒 Panier",
            font=("Segoe UI", 28, "bold"),
            bootstyle=PRIMARY
        ).pack(side=LEFT)
        
        self.cart_count_label = ttk.Label(
            cart_header,
            text="0 article",
            font=("Segoe UI", 14),
            bootstyle=INFO
        )
        self.cart_count_label.pack(side=LEFT, padx=(15, 0))
        
        # Clear cart button
        ttk.Button(
            cart_header,
            text="🗑 Vider",
            bootstyle="danger-outline",
            command=self.clear_cart,
            width=10
        ).pack(side=RIGHT)
        
        # Cart items area (scrollable)
        cart_scroll_frame = ttk.Frame(cart_content)
        cart_scroll_frame.pack(fill=BOTH, expand=TRUE, pady=(0, 20))
        
        self.cart_canvas = ttk.Canvas(cart_scroll_frame, highlightthickness=0)
        cart_scrollbar = ttk.Scrollbar(
            cart_scroll_frame,
            orient=VERTICAL,
            command=self.cart_canvas.yview,
            bootstyle="light-round"
        )
        
        self.cart_items_frame = ttk.Frame(self.cart_canvas)
        self.cart_items_frame.bind(
            "<Configure>",
            lambda e: self.cart_canvas.configure(scrollregion=self.cart_canvas.bbox("all"))
        )
        
        self.cart_canvas_window = self.cart_canvas.create_window(
            (0, 0),
            window=self.cart_items_frame,
            anchor="nw"
        )
        self.cart_canvas.configure(yscrollcommand=cart_scrollbar.set)
        self.cart_canvas.bind('<Configure>', self._on_cart_canvas_configure)
        
        self.cart_canvas.pack(side=LEFT, fill=BOTH, expand=TRUE)
        cart_scrollbar.pack(side=RIGHT, fill=Y)
        
        # Empty cart message
        self.empty_cart_frame = ttk.Frame(self.cart_items_frame)
        self._show_empty_cart()
        
        # Divider
        ttk.Separator(cart_content, bootstyle=SECONDARY).pack(fill=X, pady=(0, 15))
        
        # Summary section
        summary = ttk.Frame(cart_content)
        summary.pack(fill=X, pady=(0, 20))
        
        # Subtotal
        subtotal_row = ttk.Frame(summary)
        subtotal_row.pack(fill=X, pady=(0, 5))
        
        ttk.Label(
            subtotal_row,
            text="Sous-total",
            font=("Segoe UI", 12),
            bootstyle=SECONDARY
        ).pack(side=LEFT)
        
        self.subtotal_label = ttk.Label(
            subtotal_row,
            text="0.00 TND",
            font=("Segoe UI", 12, "bold"),
            bootstyle=SECONDARY
        )
        self.subtotal_label.pack(side=RIGHT)
        
        # Total
        ttk.Separator(summary, bootstyle=SECONDARY).pack(fill=X, pady=10)
        
        total_row = ttk.Frame(summary)
        total_row.pack(fill=X)
        
        ttk.Label(
            total_row,
            text="Total",
            font=("Segoe UI", 18, "bold"),
            bootstyle=PRIMARY
        ).pack(side=LEFT)
        
        self.total_label = ttk.Label(
            total_row,
            text="0.00 TND",
            font=("Segoe UI", 24, "bold"),
            bootstyle=SUCCESS
        )
        self.total_label.pack(side=RIGHT)
        
        # Checkout button
        self.checkout_btn = ttk.Button(
            cart_content,
            text="💳 Finaliser la Vente",
            bootstyle=SUCCESS,
            command=self.complete_sale,
            state=DISABLED
        )
        self.checkout_btn.pack(fill=X, ipady=15)
    
    def _on_cart_canvas_configure(self, event):
        """Handle cart canvas resize"""
        self.cart_canvas.itemconfig(self.cart_canvas_window, width=event.width)
    
    def _show_empty_cart(self):
        """Display empty cart message"""
        self.empty_cart_frame.pack(fill=BOTH, expand=TRUE, pady=40)
        
        ttk.Label(
            self.empty_cart_frame,
            text="🛒",
            font=("Segoe UI", 48),
            bootstyle=SECONDARY
        ).pack(pady=(0, 10))
        
        ttk.Label(
            self.empty_cart_frame,
            text="Votre panier est vide",
            font=("Segoe UI", 14, "bold"),
            bootstyle=SECONDARY
        ).pack()
        
        ttk.Label(
            self.empty_cart_frame,
            text="Recherchez et ajoutez des produits pour commencer",
            font=("Segoe UI", 10),
            bootstyle=SECONDARY
        ).pack(pady=(5, 0))
    
    def _hide_empty_cart(self):
        """Hide empty cart message"""
        self.empty_cart_frame.pack_forget()
    
    def add_to_cart(self):
        """Add current product to cart"""
        if not self.current_product:
            messagebox.showwarning("Aucun Produit", "Veuillez d'abord rechercher un produit.")
            return
        
        try:
            quantity = int(self.quantity_var.get() or 1)
            if quantity <= 0:
                messagebox.showwarning("Quantité Invalide", "La quantité doit être au moins 1.")
                return
        except ValueError:
            messagebox.showwarning("Quantité Invalide", "Veuillez saisir un nombre valide.")
            return
        
        _, ref, name, brand, size, _, price, stock, _ = self.current_product
        
        # Check stock
        current_qty = self.cart.get(ref, {}).get('quantity', 0)
        total_qty = current_qty + quantity
        
        if total_qty > stock:
            messagebox.showwarning(
                "Stock Insuffisant",
                f"Stock insuffisant pour {name}.\nDisponible : {stock}\nDans le panier : {current_qty}"
            )
            return
        
        # Add to cart
        if ref in self.cart:
            self.cart[ref]['quantity'] += quantity
        else:
            self.cart[ref] = {'product': self.current_product, 'quantity': quantity}
        
        # Update UI
        self._render_cart()
        self._update_totals()
        
        # Clear and reset
        self.ref_var.set("")
        self.quantity_var.set("1")
        self.clear_product_display()
        self.ref_entry.focus()
        
        # Show brief success feedback
        self.add_btn.config(text="✓ Ajouté !")
        self.after(1000, lambda: self.add_btn.config(text="✓ Ajouter au Panier") if self.add_btn.winfo_exists() else None)
    
    def _render_cart(self):
        """Render all cart items"""
        # Clear existing items
        for widget in self.cart_items_frame.winfo_children():
            widget.destroy()
        
        if not self.cart:
            self._show_empty_cart()
            self.checkout_btn.state(['disabled'])
            return
        
        self._hide_empty_cart()
        self.checkout_btn.state(['!disabled'])
        
        for ref, item_data in self.cart.items():
            self._render_cart_item(ref, item_data)
        
        # Update cart count
        total_items = sum(item['quantity'] for item in self.cart.values())
        self.cart_count_label.config(text=f"{total_items} article{'s' if total_items != 1 else ''}")
    
    def _render_cart_item(self, ref, item_data):
        """Render a single cart item"""
        product = item_data['product']
        quantity = item_data['quantity']
        
        _, ref, name, brand, size, _, price, stock, _ = product
        item_total = price * quantity
        
        # Item card
        item_card = ttk.Frame(self.cart_items_frame, bootstyle=LIGHT)
        item_card.pack(fill=X, pady=(0, 8), padx=2)
        
        item_content = ttk.Frame(item_card)
        item_content.pack(fill=X, padx=12, pady=10)
        
        # Top row: Name and Remove button
        top_row = ttk.Frame(item_content)
        top_row.pack(fill=X, pady=(0, 5))
        
        ttk.Label(
            top_row,
            text=name,
            font=("Segoe UI", 11, "bold"),
            bootstyle=PRIMARY,
            wraplength=300
        ).pack(side=LEFT, anchor='w')
        
        ttk.Button(
            top_row,
            text="✖",
            bootstyle="danger-link",
            command=lambda r=ref: self.remove_from_cart(r),
            width=3
        ).pack(side=RIGHT)
        
        # Product details
        ttk.Label(
            item_content,
            text=f"{brand} • {size}",
            font=("Segoe UI", 9),
            bootstyle=SECONDARY
        ).pack(anchor='w', pady=(0, 8))
        
        # Bottom row: Quantity controls and Price
        bottom_row = ttk.Frame(item_content)
        bottom_row.pack(fill=X)
        
        # Quantity controls
        qty_frame = ttk.Frame(bottom_row)
        qty_frame.pack(side=LEFT)
        
        ttk.Button(
            qty_frame,
            text="−",
            bootstyle="secondary-outline",
            command=lambda r=ref: self.update_cart_quantity(r, -1),
            width=2
        ).pack(side=LEFT, padx=(0, 5))
        
        ttk.Label(
            qty_frame,
            text=str(quantity),
            font=("Segoe UI", 11, "bold"),
            bootstyle=PRIMARY,
            width=3,
            anchor=CENTER
        ).pack(side=LEFT)
        
        ttk.Button(
            qty_frame,
            text="+",
            bootstyle="secondary-outline",
            command=lambda r=ref: self.update_cart_quantity(r, 1),
            width=2
        ).pack(side=LEFT, padx=(5, 0))
        
        # Price
        ttk.Label(
            bottom_row,
            text=f"{item_total:.2f} TND",
            font=("Segoe UI", 13, "bold"),
            bootstyle=SUCCESS
        ).pack(side=RIGHT)
    
    def update_cart_quantity(self, ref, change):
        """Update quantity of item in cart"""
        if ref not in self.cart:
            return
        
        item = self.cart[ref]
        new_qty = item['quantity'] + change
        
        if new_qty <= 0:
            self.remove_from_cart(ref)
            return
        
        # Check stock
        _, _, _, _, _, _, _, stock, _ = item['product']
        if new_qty > stock:
            messagebox.showinfo("Limite de Stock", f"Le stock maximum disponible est de {stock}")
            return
        
        item['quantity'] = new_qty
        self._render_cart()
        self._update_totals()
    
    def remove_from_cart(self, ref):
        """Remove item from cart"""
        if ref in self.cart:
            del self.cart[ref]
            self._render_cart()
            self._update_totals()
    
    def clear_cart(self):
        """Clear all items from cart"""
        if not self.cart:
            return
        
        if messagebox.askyesno("Vider le Panier", "Supprimer tous les articles du panier ?"):
            self.cart.clear()
            self._render_cart()
            self._update_totals()
    
    def _update_totals(self):
        """Update subtotal and total displays"""
        subtotal = sum(
            item['product'][6] * item['quantity']
            for item in self.cart.values()
        )
        
        self.subtotal_label.config(text=f"{subtotal:.2f} TND")
        self.total_label.config(text=f"{subtotal:.2f} TND")
    
    def increase_quantity(self):
        """Increase quantity input"""
        try:
            current = int(self.quantity_var.get() or 0)
            self.quantity_var.set(str(current + 1))
        except ValueError:
            self.quantity_var.set("1")
    
    def decrease_quantity(self):
        """Decrease quantity input"""
        try:
            current = int(self.quantity_var.get() or 1)
            if current > 1:
                self.quantity_var.set(str(current - 1))
        except ValueError:
            self.quantity_var.set("1")
    
    def complete_sale(self):
        """Process the complete sale"""
        if not self.cart:
            messagebox.showwarning("Panier Vide", "Veuillez d'abord ajouter des produits au panier.")
            return
        
        try:
            # Verify stock for all items
            for ref, item in self.cart.items():
                _, _, name, _, _, _, _, stock, _ = item['product']
                if item['quantity'] > stock:
                    messagebox.showwarning(
                        "Stock Insuffisant",
                        f"Stock insuffisant pour {name}.\nDisponible : {stock}"
                    )
                    return
            # Process each sale
            total_amount = 0
            for ref, item in self.cart.items():
                sale_total = add_sale(ref, item['quantity'])
                total_amount += sale_total
            # Show success message
            items_count = sum(item['quantity'] for item in self.cart.values())
            messagebox.showinfo(
                "Vente Finalisée ! 🎉",
                f"Vente effectuée avec succès !\n\n"
                f"Articles : {items_count}\n"
                f"Total : {total_amount:.2f} TND\n\n"
                f"Merci !"
            )
            # Redirect to dashboard after sale
            if self.winfo_exists():
                self.destroy()
                from ui.dashboard import Dashboard
                Dashboard(self.master)
        except Exception as e:
            messagebox.showerror("Erreur", f"Échec de la finalisation de la vente : {str(e)}")
    
    def back_to_dashboard(self):
        """Return to dashboard"""
        if self.cart and not messagebox.askyesno(
            "Panier Non Sauvegardé",
            "Vous avez des articles dans votre panier. Quitter quand même ?"
        ):
            return
        
        self.destroy()
        from ui.dashboard import Dashboard
        Dashboard(self.master)