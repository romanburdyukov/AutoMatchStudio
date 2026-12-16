from decimal import Decimal, ROUND_HALF_UP


def plan(data, cars):
    if not isinstance(data, dict):
        raise ValueError
    for field, cap in [('limit', 100000000), ('km', 300000), ('price', 1000)]:
        value = data.get(field)
        if type(value) is not int or not 0 <= value <= cap:
            raise ValueError
    result = []
    for car in cars:
        fuel = Decimal(str(car['fuel'])) * data['km'] * data['price'] / 100
        cost = int(fuel.quantize(Decimal(1), rounding=ROUND_HALF_UP))
        total = car['price'] + cost
        result.append(dict(**car, annual=cost, total=total, balance=data['limit'] - total))
    return sorted(result, key=lambda car: car['total'])
