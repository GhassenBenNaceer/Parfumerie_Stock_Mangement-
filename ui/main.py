import ttkbootstrap as ttk
from ui.dashboard import Dashboard


def main():
    app = ttk.Window(themename="cosmo")  # ttkbootstrap main window
    app.title("Système de gestion de Parfumerie")
    app.geometry("600x500")

    # Load Dashboard page
    dashboard = Dashboard(app)

    app.mainloop()

if __name__ == "__main__":
    main()

