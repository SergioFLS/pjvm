import struct

from pjvm import classfile, descriptors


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

        stack = []
        pc = 0
        bcode = code.code
        while pc < len(bcode):
            op = bcode[pc]
            pc += 1
            match op:
                case 0x02 | 0x03 | 0x04 | 0x05 | 0x06 | 0x07 | 0x08:
                    # iconst -1 to 5
                    stack.append(op - 3)
                case 0x10:
                    # bipush
                    a = struct.unpack('>b', bcode[pc:pc+1])[0]
                    pc += 1
                    stack.append(a)
                case 0x1A:
                    # iload 0
                    stack.append(parameters[0])
                case 0x1B:
                    # iload 1
                    stack.append(parameters[1])
                case 0x60:
                    # iadd
                    a = stack.pop()
                    b = stack.pop()
                    stack.append(a + b)
                case 0x64:
                    # isub
                    b = stack.pop()
                    a = stack.pop()
                    stack.append(a - b)
                case 0x99:
                    # ifeq
                    branch = struct.unpack('>H', bcode[pc:pc+2])[0]
                    pc -= 1
                    a = stack.pop()
                    if a == 0:
                        pc += branch
                        #print(f'branching to {pc}')
                    else:
                        pc += 3
                case 0xA0:
                    # if_icmpne
                    branch = struct.unpack('>H', bcode[pc:pc+2])[0]
                    pc -= 1
                    b = stack.pop()
                    a = stack.pop()
                    if a != b:
                        pc += branch
                        #print(f'branching to {pc}')
                    else:
                        pc += 3
                case 0xA4:
                    # if_icmple
                    branch = struct.unpack('>H', bcode[pc:pc+2])[0]
                    pc -= 1
                    b = stack.pop()
                    a = stack.pop()
                    if a < b:
                        pc += branch
                        #print(f'branching to {pc}')
                    else:
                        pc += 3
                case 0xAC:
                    # ireturn
                    a = stack.pop()
                    #print(f'ireturn: {a}')
                    return a
                case 0xB8:
                    # invokestatic
                    method_reference_index = struct.unpack('>H', bcode[pc:pc+2])[0]
                    method_reference = cl.constant_pool.get_method_reference(method_reference_index)
                    #clazz = cl.constant_pool.get_class_info(method_reference.class_index)
                    name_and_type = cl.constant_pool.get_name_and_type(method_reference.name_and_type_index)
                    pc += 2
                    #print(method_reference)
                    #print(clazz)
                    #print(name_and_type)

                    method_name = cl.constant_pool[name_and_type.name_index].data.value
                    method_descriptor = cl.constant_pool[name_and_type.descriptor_index].data.value
                    #print(method_name, method_descriptor)

                    #print(cl.find_method(method_name, method_descriptor))
                    input_parameters = []
                    for _ in descriptors.MethodDescriptor.parse(method_descriptor).parameters:
                        input_parameters.append(stack.pop())
                    output = self.invoke_static(method_name, method_descriptor, input_parameters)

                    stack.append(output)

                case _:
                    raise RuntimeError(f'unknown opcode {hex(op)}')

if __name__ == '__main__':
    def main():
        global cl
        with open('Hello.class', 'rb') as f:
            cl = classfile.ClassFile.from_file(f)

        assert cl.methods[1].name is not None
        assert cl.methods[1].descriptor is not None
        assert (cl.methods[1].name.value + cl.methods[1].descriptor.value) == 'add(II)I'

        vm = VirtualMachine(cl)
        vm.invoke_static('add', '(II)I')
            #print(stack)
        
        for method in cl.methods:
            assert method.name
            assert method.descriptor
            print(method.name.value)
            print(method.parse_descriptor())

    main()


