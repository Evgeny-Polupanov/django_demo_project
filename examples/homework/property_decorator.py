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
        pass

    def __set__(self, obj: any, value: any) -> None:
        pass

    def __delete__(self, obj: any) -> None:
        pass

    def getter(self, fget: Callable) -> "MyProperty":
        pass

    def setter(self, fset: Callable) -> "MyProperty":
        pass

    def deleter(self, fdel: Callable) -> "MyProperty":
        pass


class MyClass:
    @MyProperty
    def property(self):
        return 3.14


my_object = MyClass()
print(my_object.property)
