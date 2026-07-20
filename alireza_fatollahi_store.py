import json
from typing import Dict, List, Optional


class Product:
    """Represents a product in the store."""

    def __init__(self, name: str, price: float, stock: int, category: str) -> None:
        self.name = name
        self.price = price
        self.stock = stock
        self.category = category

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "price": self.price,
            "stock": self.stock,
            "category": self.category
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Product":
        return cls(
            name=data["name"],
            price=data["price"],
            stock=data["stock"],
            category=data.get("category", "General")
        )


class Customer:
    """Represents a customer account."""

    def __init__(self, username: str, password: str) -> None:
        self.username = username
        self.password = password
        self.purchase_history: List[dict] = []

    def add_purchase(self, invoice: dict) -> None:
        self.purchase_history.append(invoice)

    def to_dict(self) -> dict:
        return {
            "username": self.username,
            "password": self.password,
            "purchase_history": self.purchase_history
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Customer":
        customer = cls(data["username"], data["password"])
        customer.purchase_history = data.get("purchase_history", [])
        return customer


class Store:
    """Handles store products and customer accounts."""

    def __init__(self) -> None:
        self.products: Dict[str, Product] = {}
        self.customers: Dict[str, Customer] = {}

    def add_product(self, name: str, price: float, stock: int, category: str) -> bool:
        if name in self.products:
            return False
        self.products[name] = Product(name, price, stock, category)
        return True

    def list_products(self) -> None:
        if not self.products:
            print("No products available.")
            return

        print("\nStore Products:")
        for product in self.products.values():
            print(
                f"Name: {product.name} | "
                f"Category: {product.category} | "
                f"Price: {product.price} | "
                f"Stock: {product.stock}"
            )

    def find_product(self, name: str) -> Optional[Product]:
        return self.products.get(name)

    def register_customer(self, username: str, password: str) -> bool:
        if username in self.customers:
            return False
        self.customers[username] = Customer(username, password)
        return True

    def login_customer(self, username: str, password: str) -> Optional[Customer]:
        customer = self.customers.get(username)
        if customer and customer.password == password:
            return customer
        return None

    def save_to_json(self, filename: str = "store_data.json") -> None:
        data = {
            "products": [product.to_dict() for product in self.products.values()],
            "customers": [customer.to_dict() for customer in self.customers.values()]
        }
        with open(filename, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)

    def load_from_json(self, filename: str = "store_data.json") -> None:
        try:
            with open(filename, "r", encoding="utf-8") as file:
                data = json.load(file)

            self.products = {
                item["name"]: Product.from_dict(item)
                for item in data.get("products", [])
            }

            self.customers = {
                item["username"]: Customer.from_dict(item)
                for item in data.get("customers", [])
            }

        except FileNotFoundError:
            self.products = {}
            self.customers = {}


class CartItem:
    """Represents one item inside a shopping cart."""

    def __init__(self, product: Product, quantity: int) -> None:
        self.product = product
        self.quantity = quantity

    def get_total_price(self) -> float:
        return self.product.price * self.quantity


class Cart:
    """Handles customer cart operations."""

    def __init__(self) -> None:
        self.items: Dict[str, CartItem] = {}

    def add_to_cart(self, product: Product, quantity: int) -> bool:
        if quantity <= 0:
            return False

        if product.stock < quantity:
            return False

        if product.name in self.items:
            current_quantity = self.items[product.name].quantity
            if product.stock < quantity:
                return False
            self.items[product.name].quantity += quantity
        else:
            self.items[product.name] = CartItem(product, quantity)

        product.stock -= quantity
        return True

    def remove_from_cart(self, product_name: str, quantity: int) -> bool:
        if product_name not in self.items or quantity <= 0:
            return False

        cart_item = self.items[product_name]

        if quantity > cart_item.quantity:
            return False

        cart_item.quantity -= quantity
        cart_item.product.stock += quantity

        if cart_item.quantity == 0:
            del self.items[product_name]

        return True

    def view_cart(self) -> None:
        if not self.items:
            print("Your cart is empty.")
            return

        print("\nYour Cart:")
        for item in self.items.values():
            print(
                f"{item.product.name} | "
                f"Quantity: {item.quantity} | "
                f"Unit Price: {item.product.price} | "
                f"Total: {item.get_total_price()}"
            )
        print(f"Cart Total: {self.calculate_total()}")

    def calculate_total(self) -> float:
        return sum(item.get_total_price() for item in self.items.values())

    def checkout(self, customer: Customer) -> None:
        if not self.items:
            print("Your cart is empty.")
            return

        print("\nFinal Invoice:")
        invoice_items = []

        for item in self.items.values():
            line = {
                "product": item.product.name,
                "quantity": item.quantity,
                "unit_price": item.product.price,
                "total_price": item.get_total_price()
            }
            invoice_items.append(line)
            print(
                f"{item.product.name} | "
                f"Quantity: {item.quantity} | "
                f"Unit Price: {item.product.price} | "
                f"Total: {item.get_total_price()}"
            )

        total_amount = self.calculate_total()
        print(f"Total Amount: {total_amount}")

        invoice = {
            "items": invoice_items,
            "total_amount": total_amount
        }
        customer.add_purchase(invoice)
        self.items.clear()
        print("Purchase completed successfully.")


class StoreApp:
    """CLI application for store management."""

    def __init__(self) -> None:
        self.store = Store()
        self.store.load_from_json()
        self.manager_username = "admin"
        self.manager_password = "1234"
        self.current_customer: Optional[Customer] = None
        self.current_cart: Optional[Cart] = None

    def run(self) -> None:
        while True:
            print("\n=== Store Menu ===")
            print("1. Manager")
            print("2. Customer")
            print("3. Exit")

            choice = input("Choose an option: ").strip()

            if choice == "1":
                self.manager_menu()
            elif choice == "2":
                self.customer_entry_menu()
            elif choice == "3":
                self.store.save_to_json()
                print("Data saved. Goodbye.")
                break
            else:
                print("Invalid choice.")

    def manager_login(self) -> bool:
        username = input("Manager username: ").strip()
        password = input("Manager password: ").strip()
        return username == self.manager_username and password == self.manager_password

    def manager_menu(self) -> None:
        if not self.manager_login():
            print("Invalid manager credentials.")
            return

        while True:
            print("\n=== Manager Menu ===")
            print("1. Add product")
            print("2. View products")
            print("3. Save data")
            print("4. Back")

            choice = input("Choose an option: ").strip()

            if choice == "1":
                self.add_product_flow()
            elif choice == "2":
                self.store.list_products()
            elif choice == "3":
                self.store.save_to_json()
                print("Data saved successfully.")
            elif choice == "4":
                break
            else:
                print("Invalid choice.")

    def add_product_flow(self) -> None:
        name = input("Product name: ").strip()
        category = input("Category: ").strip()

        try:
            price = float(input("Price: ").strip())
            stock = int(input("Stock: ").strip())
        except ValueError:
            print("Invalid price or stock.")
            return

        if price <= 0 or stock < 0:
            print("Price must be positive and stock cannot be negative.")
            return

        if self.store.add_product(name, price, stock, category):
            print("Product added successfully.")
        else:
            print("Product already exists.")

    def customer_entry_menu(self) -> None:
        while True:
            print("\n=== Customer Access ===")
            print("1. Register")
            print("2. Login")
            print("3. Back")

            choice = input("Choose an option: ").strip()

            if choice == "1":
                self.customer_register_flow()
            elif choice == "2":
                self.customer_login_flow()
                if self.current_customer is not None:
                    self.customer_menu()
            elif choice == "3":
                break
            else:
                print("Invalid choice.")

    def customer_register_flow(self) -> None:
        username = input("Choose username: ").strip()
        password = input("Choose password: ").strip()

        if not username or not password:
            print("Username and password cannot be empty.")
            return

        if self.store.register_customer(username, password):
            self.store.save_to_json()
            print("Registration successful.")
        else:
            print("Username already exists.")

    def customer_login_flow(self) -> None:
        username = input("Username: ").strip()
        password = input("Password: ").strip()

        customer = self.store.login_customer(username, password)
        if customer is None:
            print("Invalid username or password.")
            return

        self.current_customer = customer
        self.current_cart = Cart()
        print(f"Welcome, {customer.username}.")

    def customer_logout(self) -> None:
        self.current_customer = None
        self.current_cart = None
        print("Logged out successfully.")

    def customer_menu(self) -> None:
        while self.current_customer is not None:
            print(f"\n=== Customer Menu ({self.current_customer.username}) ===")
            print("1. View products")
            print("2. Add to cart")
            print("3. Remove from cart")
            print("4. View cart")
            print("5. Checkout")
            print("6. View purchase history")
            print("7. Logout")

            choice = input("Choose an option: ").strip()

            if choice == "1":
                self.store.list_products()
            elif choice == "2":
                self.add_to_cart_flow()
            elif choice == "3":
                self.remove_from_cart_flow()
            elif choice == "4":
                if self.current_cart:
                    self.current_cart.view_cart()
            elif choice == "5":
                if self.current_cart and self.current_customer:
                    self.current_cart.checkout(self.current_customer)
                    self.store.save_to_json()
            elif choice == "6":
                self.show_purchase_history()
            elif choice == "7":
                self.store.save_to_json()
                self.customer_logout()
            else:
                print("Invalid choice.")

    def add_to_cart_flow(self) -> None:
        product_name = input("Enter product name: ").strip()
        product = self.store.find_product(product_name)

        if product is None:
            print("Product not found.")
            return

        try:
            quantity = int(input("Enter quantity: ").strip())
        except ValueError:
            print("Invalid quantity.")
            return

        if self.current_cart and self.current_cart.add_to_cart(product, quantity):
            print("Product added to cart.")
        else:
            print("Could not add product to cart. Check stock or quantity.")

    def remove_from_cart_flow(self) -> None:
        product_name = input("Enter product name to remove: ").strip()

        try:
            quantity = int(input("Enter quantity to remove: ").strip())
        except ValueError:
            print("Invalid quantity.")
            return

        if self.current_cart and self.current_cart.remove_from_cart(product_name, quantity):
            print("Product removed from cart.")
        else:
            print("Could not remove product from cart.")

    def show_purchase_history(self) -> None:
        if self.current_customer is None:
            print("No customer logged in.")
            return

        if not self.current_customer.purchase_history:
            print("No purchase history found.")
            return

        print(f"\nPurchase History for {self.current_customer.username}:")
        for index, invoice in enumerate(self.current_customer.purchase_history, start=1):
            print(f"\nInvoice {index}:")
            for item in invoice["items"]:
                print(
                    f"{item['product']} | "
                    f"Quantity: {item['quantity']} | "
                    f"Unit Price: {item['unit_price']} | "
                    f"Total: {item['total_price']}"
                )
            print(f"Total Amount: {invoice['total_amount']}")


if __name__ == "__main__":
    app = StoreApp()
    app.run()
