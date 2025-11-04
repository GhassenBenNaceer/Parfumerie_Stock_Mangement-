import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
from backend.products import add_product, update_product

class ProductForm(ttk.Frame):
    def __init__(self, master, product=None, *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        self.pack(fill=BOTH, expand=TRUE, padx=40, pady=40)
        
        # Store product for editing
        self.product = product
        self.is_edit_mode = product is not None
        
        # Header Section
        header_frame = ttk.Frame(self)
        header_frame.pack(fill=X, pady=(0, 30))
        
        ttk.Label(
            header_frame,
            text="Modifier le produit" if self.is_edit_mode else "Nouveau produit",
            font=("Segoe UI", 24, "bold"),
            bootstyle=PRIMARY
        ).pack(side=LEFT)

        # Back Button
        ttk.Button(
            header_frame,
            text="← Retour",
            bootstyle="secondary-outline",
            command=self.back_to_stock,
            padding=(10, 5)
        ).pack(side=RIGHT)

        # Form Content
        form_frame = ttk.Frame(self)
        form_frame.pack(fill=BOTH, expand=TRUE)

        # Product Details Form
        details_frame = ttk.Labelframe(form_frame, text="Détails du produit", padding=20)
        details_frame.pack(fill=X, pady=(0, 20))

        # Reference
        ref_frame = ttk.Frame(details_frame)
        ref_frame.pack(fill=X, pady=(0, 15))
        ttk.Label(ref_frame, text="Référence :", width=15).pack(side=LEFT)
        self.ref_var = ttk.StringVar(value=product[1] if self.is_edit_mode else "")
        ref_entry = ttk.Entry(ref_frame, textvariable=self.ref_var)
        ref_entry.pack(side=LEFT, fill=X, expand=TRUE)
        if self.is_edit_mode:
            ref_entry.configure(state='disabled')

        # Name
        name_frame = ttk.Frame(details_frame)
        name_frame.pack(fill=X, pady=(0, 15))
        ttk.Label(name_frame, text="Nom :", width=15).pack(side=LEFT)
        self.name_var = ttk.StringVar(value=product[2] if self.is_edit_mode else "")
        ttk.Entry(name_frame, textvariable=self.name_var).pack(side=LEFT, fill=X, expand=TRUE)

        # Brand
        brand_frame = ttk.Frame(details_frame)
        brand_frame.pack(fill=X, pady=(0, 15))
        ttk.Label(brand_frame, text="Marque :", width=15).pack(side=LEFT)
        self.brand_var = ttk.StringVar(value=product[3] if self.is_edit_mode else "")
        ttk.Entry(brand_frame, textvariable=self.brand_var).pack(side=LEFT, fill=X, expand=TRUE)

        # Size
        size_frame = ttk.Frame(details_frame)
        size_frame.pack(fill=X, pady=(0, 15))
        ttk.Label(size_frame, text="Taille :", width=15).pack(side=LEFT)
        self.size_var = ttk.StringVar(value=product[4] if self.is_edit_mode else "")
        ttk.Entry(size_frame, textvariable=self.size_var).pack(side=LEFT, fill=X, expand=TRUE)

        # Pricing Frame
        pricing_frame = ttk.Labelframe(form_frame, text="Prix", padding=20)
        pricing_frame.pack(fill=X, pady=(0, 20))

        # Buying Price
        buying_frame = ttk.Frame(pricing_frame)
        buying_frame.pack(fill=X, pady=(0, 15))
        ttk.Label(buying_frame, text="Prix d'achat :", width=15).pack(side=LEFT)
        self.buying_var = ttk.StringVar(value=product[5] if self.is_edit_mode else "")
        ttk.Entry(buying_frame, textvariable=self.buying_var).pack(side=LEFT, fill=X, expand=TRUE)

        # Selling Price
        selling_frame = ttk.Frame(pricing_frame)
        selling_frame.pack(fill=X)
        ttk.Label(selling_frame, text="Prix de vente :", width=15).pack(side=LEFT)
        self.selling_var = ttk.StringVar(value=product[6] if self.is_edit_mode else "")
        ttk.Entry(selling_frame, textvariable=self.selling_var).pack(side=LEFT, fill=X, expand=TRUE)

        # Stock Frame
        stock_frame = ttk.Labelframe(form_frame, text="Informations sur le stock", padding=20)
        stock_frame.pack(fill=X, pady=(0, 20))

        # Quantity
        quantity_frame = ttk.Frame(stock_frame)
        quantity_frame.pack(fill=X, pady=(0, 15))
        ttk.Label(quantity_frame, text="Quantité :", width=15).pack(side=LEFT)
        self.quantity_var = ttk.StringVar(value=product[7] if self.is_edit_mode else "0")
        ttk.Entry(quantity_frame, textvariable=self.quantity_var).pack(side=LEFT, fill=X, expand=TRUE)

        # Barcode (Optional)
        barcode_frame = ttk.Frame(stock_frame)
        barcode_frame.pack(fill=X)
        ttk.Label(barcode_frame, text="Code-barres :", width=15).pack(side=LEFT)
        self.barcode_var = ttk.StringVar(value=product[8] if self.is_edit_mode and product[8] else "")
        ttk.Entry(barcode_frame, textvariable=self.barcode_var).pack(side=LEFT, fill=X, expand=TRUE)

        # Action Buttons
        buttons_frame = ttk.Frame(self)
        buttons_frame.pack(fill=X, pady=(20, 0))

        ttk.Button(
            buttons_frame,
            text="Effacer le formulaire",
            bootstyle="secondary-outline",
            command=self.clear_form,
            width=20
        ).pack(side=LEFT)

        ttk.Button(
            buttons_frame,
            text="Enregistrer le produit",
            bootstyle="success",
            command=self.save_product,
            width=20
        ).pack(side=RIGHT)

    def save_product(self):
        """Save or update the product"""
        try:
            # Validate required fields
            required_fields = {
                'Reference': self.ref_var.get(),
                'Name': self.name_var.get(),
                'Brand': self.brand_var.get(),
                'Size': self.size_var.get(),
                'Buying Price': self.buying_var.get(),
                'Selling Price': self.selling_var.get(),
                'Quantity': self.quantity_var.get()
            }

            # Check for empty required fields
            empty_fields = [k for k, v in required_fields.items() if not v.strip()]
            if empty_fields:
                messagebox.showwarning(
                    "Erreur de validation",
                    f"Veuillez remplir les champs obligatoires suivants :\n- {chr(10).join(empty_fields)}"
                )
                return

            # Validate numeric fields
            try:
                buying_price = float(self.buying_var.get())
                selling_price = float(self.selling_var.get())
                quantity = int(self.quantity_var.get())
            except ValueError:
                messagebox.showwarning(
                    "Erreur de validation",
                    "Veuillez saisir des nombres valides pour les prix et la quantité."
                )
                return

            # Get form data
            data = {
                'ref': self.ref_var.get(),
                'name': self.name_var.get(),
                'brand': self.brand_var.get(),
                'size': self.size_var.get(),
                'buying_price': buying_price,
                'selling_price': selling_price,
                'quantity': quantity,
                'barcode': self.barcode_var.get() or None
            }

            if self.is_edit_mode:
                # Update existing product
                update_product(data['ref'], **{k: v for k, v in data.items() if k != 'ref'})
                messagebox.showinfo("Succès", "Produit modifié avec succès !")
            else:
                # Add new product
                add_product(**data)
                messagebox.showinfo("Succès", "Produit ajouté avec succès !")

            # Return to stock management
            self.back_to_stock()

        except Exception as e:
            messagebox.showerror("Erreur", str(e))

    def clear_form(self):
        """Clear all form fields"""
        if not self.is_edit_mode:
            self.ref_var.set("")
        self.name_var.set("")
        self.brand_var.set("")
        self.size_var.set("")
        self.buying_var.set("")
        self.selling_var.set("")
        self.quantity_var.set("0")
        self.barcode_var.set("")

    def back_to_stock(self):
        """Return to stock management"""
        self.destroy()
        from ui.stock import StockManagement
        StockManagement(self.master)