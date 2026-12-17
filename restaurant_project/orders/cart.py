from decimal import Decimal

from menu.models import Dish

MAX_QTY = 20


class Cart:
    """Sessiyada saqlanadigan savat: {dish_id: miqdor}."""

    SESSION_KEY = "cart"

    def __init__(self, request):
        self.session = request.session
        self.cart = dict(self.session.get(self.SESSION_KEY, {}))

    def _save(self):
        self.session[self.SESSION_KEY] = self.cart
        self.session.modified = True

    def add(self, dish_id, quantity=1):
        key = str(dish_id)
        self.cart[key] = min(MAX_QTY, self.cart.get(key, 0) + quantity)
        self._save()

    def set_quantity(self, dish_id, quantity):
        key = str(dish_id)
        if quantity <= 0:
            self.cart.pop(key, None)
        else:
            self.cart[key] = min(MAX_QTY, quantity)
        self._save()

    def remove(self, dish_id):
        self.cart.pop(str(dish_id), None)
        self._save()

    def clear(self):
        self.session.pop(self.SESSION_KEY, None)
        self.session.modified = True

    def __len__(self):
        return sum(self.cart.values())

    def items(self):
        dishes = Dish.objects.select_related("category").filter(pk__in=self.cart.keys(), is_available=True)
        result = []
        for dish in dishes:
            quantity = self.cart.get(str(dish.pk), 0)
            result.append({"dish": dish, "quantity": quantity, "subtotal": dish.price * quantity})
        result.sort(key=lambda row: row["dish"].name)
        return result

    def total(self):
        return sum((row["subtotal"] for row in self.items()), Decimal("0"))

    def subtotal_of(self, dish_id):
        for row in self.items():
            if row["dish"].pk == int(dish_id):
                return row["subtotal"]
        return Decimal("0")
