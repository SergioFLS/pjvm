import subprocess
import unittest

from pjvm import classfile, vm

assembled = []

def load_class_file(s: str):
    folder = 'tests/classfiles'
    path_class = f'{folder}/{s}.class'
    path_krak = f'{folder}/{s}.j'

    if not s in assembled:
        subprocess.run(['krak2', 'asm', '--out', path_class, path_krak], check=True)
        assembled.append(s)

    return open(f'{folder}/{s}.class', 'rb')

class TestVM(unittest.TestCase):
    def test_VirtualMachine_invoke_static_getFive(self):
        with load_class_file('StaticMethodReturns5') as f:
            cl = classfile.ClassFile.from_file(f)
        
        v = vm.VirtualMachine(cl)
        result = v.invoke_static('getFive', '()I')

        self.assertEqual(result, 5)

    def test_VirtualMachine_invoke_static_fib_20(self):
        with load_class_file('Fibonacci') as f:
            cl = classfile.ClassFile.from_file(f)
        
        v = vm.VirtualMachine(cl)
        result = v.invoke_static('fib', '(I)I', [20])

        self.assertEqual(result, 6765)

    def test_VirtualMachine_invoke_static_fib_1(self):
        with load_class_file('Fibonacci') as f:
            cl = classfile.ClassFile.from_file(f)
        
        v = vm.VirtualMachine(cl)
        result = v.invoke_static('fib', '(I)I', [1])

        self.assertEqual(result, 1)

    def test_VirtualMachine_invoke_static_fib_0(self):
        with load_class_file('Fibonacci') as f:
            cl = classfile.ClassFile.from_file(f)
        
        v = vm.VirtualMachine(cl)
        result = v.invoke_static('fib', '(I)I', [0])

        self.assertEqual(result, 0)

if __name__ == '__main__':
    unittest.main()
