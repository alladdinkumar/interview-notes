from abc import ABC, abstractmethod
from dataclasses import FrozenInstanceError, asdict, dataclass, field, replace
from typing import Protocol


# @@ account
class Account:
    currency = "INR"                            # class variable, shared by all

    def __init__(self, owner, balance=0):
        self.owner = owner                      # instance variables
        self._balance = balance                 # internal by agreement

    @property
    def balance(self):                          # read like an attribute, no setter
        return self._balance

    @classmethod
    def from_text(cls, text):                   # second constructor, also right for subclasses
        owner, balance = text.split(":")
        return cls(owner, int(balance))

    @staticmethod
    def is_valid_amount(amount):
        return amount > 0

    def withdraw(self, amount):
        if not self.is_valid_amount(amount) or amount > self._balance:
            raise ValueError(f"cannot withdraw {amount}")
        self._balance -= amount

    def __repr__(self):
        return f"{type(self).__name__}({self.owner!r}, {self._balance})"


# @@ interface
class Reporter(ABC):
    @abstractmethod
    def publish(self, result: dict) -> None: ...


class ConsoleReporter(Reporter):
    def publish(self, result):
        print("result:", result)


class HasClick(Protocol):                       # nobody has to inherit from it
    def click(self) -> None: ...


def click_twice(element: HasClick):
    element.click()
    element.click()


# @@ mro
class Base:
    def setup(self):
        return ["base"]


class Database(Base):
    def setup(self):
        return ["database"] + super().setup()   # super() is Browser here, not Base


class Browser(Base):
    def setup(self):
        return ["browser"] + super().setup()


class Test(Database, Browser):
    pass


assert Test().setup() == ["database", "browser", "base"]
assert [c.__name__ for c in Test.__mro__] == ["Test", "Database", "Browser", "Base", "object"]


# @@ dataclass
@dataclass(frozen=True, slots=True)             # not changeable, hashable, no __dict__
class User:
    name: str
    role: str = "tester"
    tags: tuple = field(default=(), compare=False)


asha = User("asha")
lead = replace(asha, role="lead")               # a changed copy
assert asha == User("asha", tags=("new",)) and lead.role == "lead" and asdict(asha)["name"] == "asha"
# @@ end

if __name__ == "__main__":
    a = Account.from_text("asha:100")
    a.withdraw(30)
    assert a.balance == 70 and repr(a) == "Account('asha', 70)" and Account.currency == "INR"
    for wrong in (lambda: a.withdraw(71), lambda: a.withdraw(-1)):
        try:
            wrong()
            raise SystemExit("must fail")
        except ValueError:
            pass
    try:
        a.balance = 5
        raise SystemExit("must fail")
    except AttributeError:
        pass
    try:
        Reporter()
        raise SystemExit("must fail")
    except TypeError:
        pass
    ConsoleReporter().publish({"passed": 3})
    clicks = []
    click_twice(type("Button", (), {"click": lambda self: clicks.append(1)})())
    assert len(clicks) == 2 and len({asha, User("asha")}) == 1
    try:
        asha.role = "x"
        raise SystemExit("must fail")
    except FrozenInstanceError:
        pass
