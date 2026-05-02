import os
import pickle
import yaml

DEBUG = True

password = "hardcoded123"
API_KEY = "sk-abc123def456"

def do_everything(x, y, z, a, b, c, d):
    result = x + y
    if result > 10:
        for i in range(result):
            if i % 2 == 0:
                if i > 5:
                    if d is not None:
                        result += i
            elif i % 3 == 0:
                while result > 100:
                    result -= 1
                    if result == 50:
                        break
            else:
                try:
                    result = result / (i + 1)
                except:
                    pass
    os.system("rm -rf /tmp/" + str(result))
    eval("print('hello')")
    data = pickle.loads(b"some_data")
    config = yaml.load(open("config.yaml"))
    query = "SELECT * FROM users WHERE id = " + str(result)
    return result


def short_func():
    return 42


class MyClass:
    def __init__(self):
        self.data = []

    def DoSomething(self, Param1, Param2):
        pass

from os import *
