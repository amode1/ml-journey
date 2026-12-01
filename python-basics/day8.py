import time
from functools import wraps


# 1. Генератор батчей: разбить любую последовательность на куски по size
#    batched([1,2,3,4,5], 2) -> [1,2], [3,4], [5]
#    Работает с ЛЮБЫМ итерируемым, в том числе с генератором (у него нет len и срезов!)
def batched(iterable, size):
    x = []
    for item in iterable:
        x.append(item)
        if len(x) == size:
            yield x
            x = []
    if len(x) > 0:
        yield x


# 2. Декоратор-таймер: печатает "<имя>: X.XXXX с" и возвращает результат функции
def timer(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        t1 = time.perf_counter()
        res = func(*args, **kwargs)
        t2 = time.perf_counter()
        elapsed = t2 - t1
        print(f"{func.__name__}: {elapsed:.4f} с")
        return res

    return wrapper


# 3. Декоратор-счётчик вызовов: у обёрнутой функции появляется атрибут calls
#    Подсказка: функция — это объект, ей можно присвоить атрибут: wrapper.calls = 0
def count_calls(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.calls += 1
        res = func(*args, **kwargs)
        return res

    wrapper.calls = 0
    return wrapper


# 4. Генератор Фибоначчи (бесконечный): 0, 1, 1, 2, 3, 5, ...
def fibonacci():
    n = 0
    a = 1
    while True:
        yield n
        n, a = a, n + a


assert list(batched([1, 2, 3, 4, 5], 2)) == [[1, 2], [3, 4], [5]]
assert list(batched([], 3)) == []
assert list(batched((x for x in range(7)), 3)) == [
    [0, 1, 2],
    [3, 4, 5],
    [6],
]  # на генераторе


@timer
def slow(n):
    """Сумма до n."""
    return sum(range(n))


assert slow(10**6) == sum(range(10**6))
assert slow.__name__ == "slow" and slow.__doc__ == "Сумма до n."  # @wraps работает


@count_calls
def hi(name):
    return f"hi, {name}"


hi("a")
hi("b")
assert hi("c") == "hi, c"
assert hi.calls == 3

from itertools import islice

assert list(islice(fibonacci(), 8)) == [0, 1, 1, 2, 3, 5, 8, 13]
print("Все проверки пройдены!")
