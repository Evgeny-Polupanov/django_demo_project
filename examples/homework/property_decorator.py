from collections.abc import Callable


class MyProperty:
    def __init__(
        self,
        fget: Callable | None = None,
        fset: Callable | None = None,
        fdel: Callable | None = None,
        doc: str | None = None
    ):
        self.fget = fget
        self.fset = fset
        self.fdel = fdel
        self.__doc__ = doc or (fget.__doc__ if fget else None)

    def __get__(self, obj: any, objtype: type | None = None) -> any:
        if self.fget is None:
            raise AttributeError("Нет такого атрибута")
        return self.fget(obj)

    def __set__(self, obj: any, value: any) -> None:
        if self.fset is None:
            raise AttributeError("Нельзя изменить атрибут")
        self.fset(obj, value)

    def __delete__(self, obj: any) -> None:
        if self.fdel is None:
            raise AttributeError("Нельзя удалить атрибут")

    def setter(self, fset: Callable) -> "MyProperty":
        return MyProperty(self.fget, fset, self.fdel, self.__doc__)


class MyClass:
    _my_property = 3.14

    @MyProperty
    def my_property(self):
        return self._my_property

    @my_property.setter
    def my_property(self, value):
        self._my_property = value


my_object = MyClass()
print(my_object.my_property)
my_object.my_property = 777
print(my_object.my_property)

MyProperty()
