import unittest

from pjvm import descriptors


class TestDescriptors(unittest.TestCase):
    def test_MethodDescriptor_parse_simple(self):
        expected = descriptors.MethodDescriptor(
                [],
                descriptors.Field(descriptors.FieldType.VOID))
        parsed = descriptors.MethodDescriptor.parse('()V')
        self.assertEqual(parsed, expected)

    def test_MethodDescriptor_parse_class_reference(self):
        expected = descriptors.MethodDescriptor(
                [],
                descriptors.Field(descriptors.FieldType.REFERENCE_CLASS, 'java/lang/Object'))
        parsed = descriptors.MethodDescriptor.parse('()Ljava/lang/Object;')

        self.assertEqual(parsed, expected)
    def test_MethodDescriptor_parse_invalid(self):
        with self.assertRaises(Exception):
            descriptors.MethodDescriptor.parse('spam')

if __name__ == '__main__':
    unittest.main()
