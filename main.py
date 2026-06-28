from tkinter import *
from tkinter import messagebox
from tkinter import ttk
from PIL import Image, ImageTk
import os
from database import SessionLocal
from models import Products, Users, Orders, PickupPoints


root = Tk()
root.resizable(width=False, height=False)
root.geometry("300x270")
root.configure(bg = "#FFFFFF")

db = SessionLocal()

lb_login = Label(root, text = "Введите логин:", font=("Times New Roman", 11))
lb_login.pack()
ent_login = Entry(root, font=("Times New Roman", 11))
ent_login.pack()

lb_password = Label(root, text = "Введите пароль", font=("Times New Roman", 11))
lb_password.pack()
ent_password = Entry(root, show="*", font=("Times New Roman", 11))
ent_password.pack()


def open_main_window(fio, role):
    main_win = Toplevel(root)
    main_win.geometry("600x600")
    main_win.title("Товары")
    main_win.resizable(width=False, height=False)

    lbl_user = Label(main_win, text=f"Вы вошли как: {fio} ({role})", font=("Times New Roman", 10, "bold"))
    lbl_user.pack(anchor="ne")

    def logout():
        main_win.destroy()
        root.deiconify()

    Button(main_win, text="Выйти", font=("Times New Roman", 10), command=logout).pack(anchor="nw")

    def open_add_form():
        win = Toplevel(main_win)
        win.title("Добавление товара")
        win.geometry("300x420")

        Label(win, text="Артикул:").pack()
        ent_art = Entry(win)
        ent_art.pack()

        Label(win, text="Наименование:").pack()
        ent_name = Entry(win)
        ent_name.pack()

        db_categories = db.query(Products.category).distinct().all()
        category_values = [c[0] for c in db_categories if c[0]]

        Label(win, text="Категория:").pack()
        combo_cat = ttk.Combobox(win, values=category_values)
        combo_cat.pack()

        Label(win, text="Цена:").pack()
        ent_price = Entry(win)
        ent_price.pack()

        Label(win, text="Количество на складе:").pack()
        ent_qty = Entry(win)
        ent_qty.pack()

        Label(win, text="Действующая скидка:").pack()
        ent_disc = Entry(win)
        ent_disc.pack()

        def save():
            try:
                p_price = float(ent_price.get() or 0)
                p_qty = int(ent_qty.get() or 0)
                p_disc = int(ent_disc.get() or 0)
                if p_price < 0 or p_qty < 0 or p_disc < 0:
                    raise ValueError()
            except ValueError:
                messagebox.showerror("Ошибка", "Стоимость, количество и скидка должны быть неотрицательными!")
                return

            new_product = Products(
                article=ent_art.get(),
                name=ent_name.get(),
                category=combo_cat.get(),
                price=p_price,
                quantity=p_qty,
                discount=p_disc
            )
            db.add(new_product)
            db.commit()
            win.destroy()
            load_products()

        Button(win, text="Сохранить", command=save).pack(pady=10)

    def open_edit_form(product_id):
        win = Toplevel(main_win)
        win.title("Редактирование товара")
        win.geometry("300x480")

        Label(win, text="Артикул:").pack()
        ent_art = Entry(win)
        ent_art.pack()

        Label(win, text="Наименование:").pack()
        ent_name = Entry(win)
        ent_name.pack()

        db_categories = db.query(Products.category).distinct().all()
        category_values = [c[0] for c in db_categories if c[0]]

        Label(win, text="Категория:").pack()
        combo_cat = ttk.Combobox(win, values=category_values)
        combo_cat.pack()

        Label(win, text="Цена:").pack()
        ent_price = Entry(win)
        ent_price.pack()

        Label(win, text="Количество на складе:").pack()
        ent_qty = Entry(win)
        ent_qty.pack()

        Label(win, text="Действующая скидка:").pack()
        ent_disc = Entry(win)
        ent_disc.pack()

        product = db.query(Products).get(product_id)

        ent_art.insert(0, product.article)
        ent_art.config(state="readonly")
        ent_name.insert(0, product.name)
        combo_cat.set(product.category)
        ent_price.insert(0, str(product.price))
        ent_qty.insert(0, str(product.quantity))
        ent_disc.insert(0, str(product.discount))

        def save():
            try:
                p_price = float(ent_price.get() or 0)
                p_qty = int(ent_qty.get() or 0)
                p_disc = int(ent_disc.get() or 0)
                if p_price < 0 or p_qty < 0 or p_disc < 0:
                    raise ValueError()
            except ValueError:
                messagebox.showerror("Ошибка", "Стоимость, количество и скидка должны быть неотрицательными!")
                return

            product.name = ent_name.get()
            product.category = combo_cat.get()
            product.price = p_price
            product.quantity = p_qty
            product.discount = p_disc

            db.commit()
            win.destroy()
            load_products()

        Button(win, text="Сохранить изменения", command=save).pack(pady=10)

        def delete_product():
            if messagebox.askyesno("Удаление", "Вы уверены, что хотите удалить товар?"):
                db.delete(product)
                db.commit()
                win.destroy()
                load_products()

        Button(win, text="Удалить товар", bg="red", fg="white", command=delete_product).pack(pady=5)

    filter_frame = Frame(main_win, pady=5, padx=10)
    if role in ["Менеджер","Администратор"]:
        filter_frame.pack(fill="x")

    Label(filter_frame, text="Поиск:", font=("Times New Roman", 10)).pack(side="left")
    ent_search = Entry(filter_frame, font=("Times New Roman", 10))
    ent_search.pack(side="left", fill="x", expand=True, padx=5)
    ent_search.bind("<KeyRelease>", lambda e: load_products())

    db_suppliers = db.query(Products.supplier).distinct().all()
    supplier_values = ["Все поставщики"] + [s[0] for s in db_suppliers if s[0]]

    Label(filter_frame, text="Поставщик:", font=("Times New Roman", 10)).pack(side="left")
    combo_supplier = ttk.Combobox(filter_frame, values=supplier_values, width=15, font=("Times New Roman", 10))
    combo_supplier.set("Все поставщики")
    combo_supplier.pack(side="left", padx=5)
    combo_supplier.bind("<<ComboboxSelected>>", lambda e: load_products())

    Label(filter_frame, text = "Сортировка:").pack(side="left", padx=5)
    combo_sort = ttk.Combobox(filter_frame, values = ["По умолчанию","Меньше на складе", "Больше на складе"])
    combo_sort.set("По умолчанию")
    combo_sort.pack(side = "left", padx=5)
    #Авто-сортировка при выборе пункта
    combo_sort.bind("<<ComboboxSelected>>", lambda e: load_products())

    if role == "Администратор":
        Button(main_win, text="Добавить товар", font=("Times New Roman", 11), bg="#7FFF00", command=open_add_form).pack(pady=5)

    def get_photo(photo_name):
        path = "picture.png"
        if photo_name and os.path.exists(photo_name):
            path = photo_name
        try:
            img = Image.open(path)
            img = img.resize((100, 100))
            return ImageTk.PhotoImage(img)
        except:
            placeholder = Image.open("picture.png").resize((100, 100))
            return ImageTk.PhotoImage(placeholder)

    canvas = Canvas(main_win)
    scrollbar = Scrollbar(main_win, orient="vertical", command=canvas.yview)

    list_frame = Frame(canvas)
    list_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

    canvas.create_window((0, 0), window=list_frame, anchor="nw", width=580)
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    def load_products():
        # Очистка старых карточек перед обновлением
        for widget in list_frame.winfo_children():
            widget.destroy()

        search_text = ent_search.get().lower()
        filter_supplier = combo_supplier.get()
        products = db.query(Products).all()

        # Фильтр по поставщику
        if filter_supplier != "Все поставщики":
            products = [p for p in products if p.supplier == filter_supplier]

        # Поиск по текстовым полям
        if search_text:
            products = [
                p for p in products
                if search_text in p.name.lower() or
                   search_text in p.manufacturer.lower() or
                   search_text in p.category.lower()
            ]
        sort_val = combo_sort.get()
        if sort_val == "Меньше на складе":
            products.sort(key=lambda p:p.quantity) # от меньшего к большему
        elif sort_val == "Больше на складе":
            products.sort(key=lambda p:p.quantity, reverse=True) #0т большему к меньшему
        # Рисуем карточки
        for p in products:
            bg_color = "#FFFFFF"
            if p.quantity == 0:
                bg_color = "#ADD8E6"
            elif p.discount and p.discount > 15:
                bg_color = "#2E8B57"

            card = Frame(list_frame, relief="solid", bd=1, pady=5, bg=bg_color)
            card.pack(fill="x", pady=5)

            img = get_photo(p.photo_path)
            lbl_img = Label(card, image=img, bg=bg_color)
            lbl_img.image = img
            lbl_img.pack(side="left", padx=10)

            info_frame = Frame(card, bg=bg_color)
            info_frame.pack(side="left", fill="both", expand=True)
            Label(info_frame, text=f"{p.category} | {p.name}", font=("Times New Roman", 11, "bold"), bg=bg_color).pack(
                anchor="w")
            Label(info_frame, text=f"Производитель {p.manufacturer} | Поставщик {p.supplier}",
                  font=("Times New Roman", 11, "bold"), bg=bg_color).pack(anchor="w")
            Label(info_frame, text=f"На складе: {p.quantity} {p.unit}", font=("Times New Roman", 11), bg=bg_color).pack(
                anchor="w")

            price_frame = Frame(info_frame, bg=bg_color)
            price_frame.pack(anchor="w")

            if p.discount and p.discount > 0:
                new_price = round(p.price * (1 - p.discount / 100), 2)
                Label(price_frame, text=f"{p.price} руб.", font=("Times New Roman", 11, "overstrike"), fg="red",
                      bg=bg_color).pack(side="left")
                Label(price_frame, text=f"  {new_price} руб.", font=("Times New Roman", 11), fg="black",
                      bg=bg_color).pack(side="left")
            else:
                Label(price_frame, text=f"{p.price} руб.", font=("Times New Roman", 11), bg=bg_color).pack(side="left")

            if role == "Администратор":
                Button(card, text="Редактировать", font=("Times New Roman", 10),
                       command=lambda prod_id=p.id: open_edit_form(prod_id)).pack(anchor="e", padx=10)

    load_products()

def try_login():
    login_val = ent_login.get()
    password_val = ent_password.get()

    user = db.query(Users).filter(Users.login == login_val, Users.password == password_val).first()

    if user:
        root.withdraw()
        open_main_window(user.fio, user.role)
    else:
        messagebox.showerror("Ошибка входа", "Неправильный логин или пароль")

def enter_as_guest():
    root.withdraw()
    open_main_window("Гость","Гость")

but_LogIn = Button(root, text="Войти", font=("Times New Roman", 11),bg = "#7FFF00", command=try_login)
but_LogIn.pack(pady = 5)

but_guest = Button(root, text="Зайти как гость", font=("Times New Roman", 11), command=enter_as_guest)
but_guest.pack(pady = 5)

root.mainloop()
db.close()