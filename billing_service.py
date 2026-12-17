from abc import ABC, abstractmethod
from decimal import Decimal, ROUND_HALF_UP
from flask import Flask, request, jsonify

app = Flask(__name__)


class BaseTariff(ABC):
    """Абстрактный базовый класс тарифа (полиморфизм ООП)."""

    def __init__(self, unlock_fee: str, rate_per_minute: str):
        self.unlock_fee = Decimal(unlock_fee)
        self.rate_per_minute = Decimal(rate_per_minute)

    @abstractmethod
    def calculate_cost(self, minutes: int) -> Decimal:
        pass

    def _round_money(self, amount: Decimal) -> Decimal:
        return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


class ScooterTariff(BaseTariff):
    """Тариф для электросамокатов: старт + поминутная оплата."""

    def __init__(self):
        super().__init__(unlock_fee="50.00", rate_per_minute="7.50")

    def calculate_cost(self, minutes: int) -> Decimal:
        total = self.unlock_fee + (self.rate_per_minute * Decimal(minutes))
        return self._round_money(total)


class BikeTariff(BaseTariff):
    """Тариф для велосипедов: бесплатный старт, ниже минута."""

    def __init__(self):
        super().__init__(unlock_fee="0.00", rate_per_minute="5.00")

    def calculate_cost(self, minutes: int) -> Decimal:
        total = self.unlock_fee + (self.rate_per_minute * Decimal(minutes))
        return self._round_money(total)


class CarTariff(BaseTariff):
    """Тариф для автомобилей: высокий старт и минута."""

    def __init__(self):
        super().__init__(unlock_fee="150.00", rate_per_minute="15.00")

    def calculate_cost(self, minutes: int) -> Decimal:
        total = self.unlock_fee + (self.rate_per_minute * Decimal(minutes))
        return self._round_money(total)


TARIFF_REGISTRY = {
    "scooter": ScooterTariff(),
    "bike": BikeTariff(),
    "car": CarTariff(),
}


@app.route("/api/calculate", methods=["POST"])
def calculate():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Ожидается JSON-тело запроса"}), 400

    transport_type = data.get("transport_type")
    minutes = data.get("minutes")

    if transport_type not in TARIFF_REGISTRY:
        return jsonify({"error": f"Неизвестный тип транспорта: {transport_type}"}), 400

    if not isinstance(minutes, int) or minutes <= 0:
        return jsonify({"error": "Поле minutes должно быть положительным целым числом"}), 400

    tariff = TARIFF_REGISTRY[transport_type]
    total_cost = tariff.calculate_cost(minutes)

    return jsonify({
        "transport_type": transport_type,
        "minutes": minutes,
        "total_cost": str(total_cost),
        "currency": "RUB"
    }), 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=True)
