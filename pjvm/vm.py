import struct

from pjvm import classfile, descriptors


class Executor:
    stack: list[int]
    parameters: list[int]
    pc: int
    bytecode: bytes
    finished: bool
    return_value: int | None
    #vm: VirtualMachine

    def __init__(self, parameters, bytecode, vm):
        self.stack = []
        self.parameters = parameters
        self.pc = 0
        self.bytecode = bytecode
        self.finished = False
        self.vm = vm

        # TODO is it just me or performance in CPython
        #      decreased after switching from 'match'?
        self.execute_table = {
                0x02: lambda: self.iconst(-1),
                0x03: lambda: self.iconst(0),
                0x04: lambda: self.iconst(1),
                0x05: lambda: self.iconst(2),
                0x06: lambda: self.iconst(3),
                0x07: lambda: self.iconst(4),
                0x08: lambda: self.iconst(5),
                0x10: lambda: self.bipush(),
                0x1A: lambda: self.iload(0),
                0x1B: lambda: self.iload(1),
                0x1C: lambda: self.iload(2),
                0x1D: lambda: self.iload(3),
                0x60: lambda: self.iadd(),
                0x64: lambda: self.isub(),
                0x99: lambda: self.ifeq(),
                0xA0: lambda: self.if_icmpne(),
                0xA4: lambda: self.if_icmple(),
                0xAC: lambda: self.ireturn(),
                0xB8: lambda: self.invokestatic(),
        }

    def step(self):
        op = self.bytecode[self.pc]
        self.pc += 1

        if op in self.execute_table:
            self.execute_table[op]()
        else:
            raise RuntimeError(f'unknown opcode {hex(op)}')

    def iconst(self, v: int):
        self.stack.append(v)

    def bipush(self):
        a = struct.unpack('>b', self.bytecode[self.pc:self.pc+1])[0]
        self.pc += 1
        self.stack.append(a)

    def iload(self, i: int):
        self.stack.append(self.parameters[i])

    def iadd(self):
        b = self.stack.pop()
        a = self.stack.pop()
        self.stack.append(a + b)

    def isub(self):
        b = self.stack.pop()
        a = self.stack.pop()
        self.stack.append(a - b)

    def ireturn(self):
        value = self.stack.pop()
        self.return_value = value
        self.finished = True

    def ifeq(self):
        branch = struct.unpack('>H', self.bytecode[self.pc:self.pc+2])[0]
        self.pc -= 1
        a = self.stack.pop()
        if a == 0:
            self.pc += branch
        else:
            self.pc += 3

    def if_icmpne(self):
        branch = struct.unpack('>H', self.bytecode[self.pc:self.pc+2])[0]
        self.pc -= 1
        b = self.stack.pop()
        a = self.stack.pop()
        if a != b:
            self.pc += branch
        else:
            self.pc += 3

    def if_icmple(self):
        branch = struct.unpack('>H', self.bytecode[self.pc:self.pc+2])[0]
        self.pc -= 1
        b = self.stack.pop()
        a = self.stack.pop()
        if a < b:
            self.pc += branch
        else:
            self.pc += 3

    def invokestatic(self):
        cl = self.vm.classfile

        method_reference_index = struct.unpack('>H', self.bytecode[self.pc:self.pc+2])[0]
        method_reference = cl.constant_pool.get_method_reference(method_reference_index)
        name_and_type = cl.constant_pool.get_name_and_type(method_reference.name_and_type_index)
        self.pc += 2

        method_name = cl.constant_pool[name_and_type.name_index].data.value
        method_descriptor = cl.constant_pool[name_and_type.descriptor_index].data.value
        input_parameters = []
        for _ in descriptors.MethodDescriptor.parse(method_descriptor).parameters:
            input_parameters.append(self.stack.pop())
        output = self.vm.invoke_static(method_name, method_descriptor, input_parameters)

        self.stack.append(output)

class VirtualMachine:
    classfile: classfile.ClassFile
    def __init__(self, c: classfile.ClassFile):
        self.classfile = c

    def invoke_static(self, name: str, descriptor: str, parameters: list[int] | None = None):
        cl = self.classfile
        method = cl.find_method(name, descriptor)
        assert method

        code = method.attributes[0].resolve_code()
        assert code is not None

        if parameters is None:
            parameters = []

        parsed_descriptor = descriptors.MethodDescriptor.parse(descriptor)
        assert len(parsed_descriptor.parameters) == len(parameters)

        executor = Executor(parameters, code.code, self)
        while not executor.finished:
            executor.step()
        return executor.return_value

if __name__ == '__main__':
    def main():
        global cl
        with open('Hello.class', 'rb') as f:
            cl = classfile.ClassFile.from_file(f)

        for method in cl.methods:
            assert method.name
            assert method.descriptor
            print(method.name.value)
            print(method.parse_descriptor())

        assert cl.methods[1].name is not None
        assert cl.methods[1].descriptor is not None
        assert (cl.methods[1].name.value + cl.methods[1].descriptor.value) == 'add(II)I'

        vm = VirtualMachine(cl)
        result = vm.invoke_static('add', '(II)I', [10, 5])
        print(f'result of add call: {result}')
        
    main()


