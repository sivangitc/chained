from typing import Any, Callable


def is_func(obj: Any) -> bool:
    return isinstance(obj, Callable) and (not isinstance(obj, type))


class Chained:
    def __init__(self, x: Any) -> None:
        self.obj = x
        self.unmask_dir()

    def unmask_dir(self) -> None:
        """make dunder function calls go to the object.
           example: calling __repr__ will invoke self.obj.__repr__"""
        for inst in self.__dir__():
            if inst not in self.obj.__dir__():
                continue
            inst_obj = self.__getattribute__(inst)
            if not is_func(inst_obj):
                continue
            if inst in ["__getattribute__", "__setattr__", "__init__", "__get__", "__getattr__"]:
                continue

            def unmask(*args: Any, **kwargs: Any) -> Any:
                return self.obj.__getattribute__(inst)(self.obj, *args, **kwargs)
            self.__setattr__(inst, unmask)

    def __getattr__(self, instance: Any) -> Any:
        """behave like __getattr__ on self.obj,
           except that if [instance] is a method make it return self.obj so it will be chainable"""
        obj = super().__getattribute__("obj")
        inst = obj.__getattribute__(instance)
        if not is_func(inst):
            return inst

        def chainable(*args: Any, **kwargs: Any) -> Any:
            inst(*args, **kwargs)
            return obj
        return chainable


if __name__ == "__main__":
    x: list = []
    Chained(x).append(1).append(2)
    print(x)

    s = {1, 2, 3, 4}
    Chained(s).remove(1).remove(2)
    print(s)
