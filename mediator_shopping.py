from abc import ABC, abstractmethod


# ---------- Mediator Interface ----------
class Mediator(ABC):
    @abstractmethod
    def notify(self, sender: "Component", event: str, data: dict = None) -> None:
        pass


# ---------- Base Component ----------
class Component:
    def __init__(self, mediator: Mediator = None):
        self._mediator = mediator

    def set_mediator(self, mediator: Mediator) -> None:
        self._mediator = mediator


# ---------- Concrete Components ----------
class Cart(Component):
    def __init__(self):
        super().__init__()
        self.items = {}  # {product_name: (price, qty)}

    def add_item(self, name: str, price: float, qty: int = 1):
        print(f"[Cart] เพิ่ม {name} x{qty} ลงตะกร้า")
        self.items[name] = (price, qty)
        self._mediator.notify(self, "item_added", {"name": name, "qty": qty})

    def total(self) -> float:
        return sum(price * qty for price, qty in self.items.values())

    def checkout(self):
        print("[Cart] กดชำระเงิน")
        self._mediator.notify(self, "checkout", {"items": self.items, "total": self.total()})


class Inventory(Component):
    def __init__(self):
        super().__init__()
        self.stock = {"เสื้อยืด": 10, "รองเท้า": 3, "กระเป๋า": 0}

    def check_stock(self, name: str, qty: int) -> bool:
        return self.stock.get(name, 0) >= qty

    def reserve(self, items: dict):
        for name, (_, qty) in items.items():
            self.stock[name] -= qty
        print(f"[Inventory] ตัดสต็อกแล้ว -> {self.stock}")
        self._mediator.notify(self, "stock_reserved", {"items": items})


class Payment(Component):
    def process(self, amount: float):
        print(f"[Payment] ชำระเงิน {amount:,.2f} บาท สำเร็จ")
        self._mediator.notify(self, "payment_success", {"amount": amount})


class Shipping(Component):
    def ship(self, items: dict):
        print(f"[Shipping] จัดส่งสินค้า: {list(items.keys())}")
        self._mediator.notify(self, "shipped", {"items": items})


class Notification(Component):
    def send(self, message: str):
        print(f"[Notification] 📩 {message}")


# ---------- Concrete Mediator ----------
class OrderMediator(Mediator):
    def __init__(self, cart, inventory, payment, shipping, notification):
        self.cart = cart
        self.inventory = inventory
        self.payment = payment
        self.shipping = shipping
        self.notification = notification

        for c in (cart, inventory, payment, shipping, notification):
            c.set_mediator(self)

    def notify(self, sender, event, data=None):
        if event == "item_added":
            if not self.inventory.check_stock(data["name"], data["qty"]):
                print(f"[Mediator] ⚠️ {data['name']} สินค้าไม่พอ นำออกจากตะกร้า")
                del self.cart.items[data["name"]]
                self.notification.send(f"ขออภัย {data['name']} หมดสต็อก")

        elif event == "checkout":
            if not data["items"]:
                self.notification.send("ตะกร้าว่างเปล่า")
                return
            self.inventory.reserve(data["items"])

        elif event == "stock_reserved":
            self.payment.process(self.cart.total())

        elif event == "payment_success":
            self.shipping.ship(self.cart.items)

        elif event == "shipped":
            self.notification.send("คำสั่งซื้อของคุณกำลังจัดส่งแล้ว 🚚")


# ---------- Client ----------
if __name__ == "__main__":
    cart = Cart()
    mediator = OrderMediator(cart, Inventory(), Payment(), Shipping(), Notification())

    cart.add_item("เสื้อยืด", 250, 2)
    cart.add_item("รองเท้า", 1200, 1)
    cart.add_item("กระเป๋า", 890, 1)   # สต็อกหมด จะถูกนำออก

    cart.checkout()