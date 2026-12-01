import subprocess
import unittest

from pjvm import classfile, vm


def load_class_file(s: str):
    folder = 'tests/classfiles'
    path_class = f'{folder}/{s}.class'
    path_krak = f'{folder}/{s}.j'

    subprocess.run(['krak2', 'asm', '--out', path_class, path_krak], check=True)
    return open(f'{folder}/{s}.class', 'rb')

class TestVM(unittest.TestCase):
    def test_VirtualMachine_invoke_static_getFive(self):
        with load_class_file('StaticMethodReturns5') as f:
            cl = classfile.ClassFile.from_file(f)
        
        v = vm.VirtualMachine(cl)
        result = v.invoke_static('getFive', '()I')

        self.assertEqual(result, 5)

if __name__ == '__main__':
    unittest.main()
