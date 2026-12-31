"""Exercise exactly the example firmware decoders without a hardware claim."""
import ast
import pathlib
import re
import shutil
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
VECTORS = [(0x0000, 0.0), (0x0190, 25.0), (0xE190, 25.0), (0x1FF0, -1.0),
           (0x1FFF, -0.0625), (0x1D80, -40.0), (0x07D0, 125.0)]

class DecoderTest(unittest.TestCase):
    def test_micropython_decoder(self):
        tree = ast.parse((ROOT / 'firmware/MicroPython/main.py').read_text())
        function = next(x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name == 'decode_temp')
        namespace = {}
        exec(compile(ast.Module(body=[function], type_ignores=[]), '<decoder>', 'exec'), namespace)
        for raw, temp in VECTORS:
            self.assertEqual(namespace['decode_temp'](raw), temp)

    @unittest.skipUnless(shutil.which('g++'), 'g++ is required to test Arduino decoder on host')
    def test_arduino_decoder(self):
        text = (ROOT / 'firmware/Arduino/Arduino.ino').read_text()
        fn = re.search(r'float decodeTemp\(uint16_t raw\)\s*\{.*?\n\}', text, re.S).group()
        with tempfile.TemporaryDirectory() as d:
            path = pathlib.Path(d)
            checks = '\n'.join(f'assert(decodeTemp(0x{raw:04x}) == {temp}f);' for raw, temp in VECTORS)
            (path/'test.cpp').write_text('#include <cstdint>\n#include <cassert>\n'+fn+'\nint main(){\n'+checks+'\n}\n')
            subprocess.run(['g++','-std=c++17','-Wall','-Wextra','-Werror',str(path/'test.cpp'),'-o',str(path/'test')],check=True)
            subprocess.run([str(path/'test')],check=True)

if __name__ == '__main__':
    unittest.main(verbosity=2)
