import os
import shutil
import tempfile
import unittest

from cdliconll2conllu.converter import CdliCoNLLtoCoNLLUConverter

RESOURCES = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, 'resources')
TEXTS = ('P100065.conll', 'P100149.conll', 'P115087.conll')


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


class TestConverter(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def convert(self, name, content):
        input_file = os.path.join(self.tmp, name)
        with open(input_file, 'w', encoding='utf-8') as f:
            f.write(content)

        output_folder = os.path.join(self.tmp, 'output')
        os.makedirs(output_folder, exist_ok=True)
        converter = CdliCoNLLtoCoNLLUConverter(input_file, output_folder, False)
        converter.convert()
        converter.writeToFile()

        return read(os.path.join(output_folder, name))

    def test_single_text(self):
        """A file with one text is converted as before"""

        for name in TEXTS:
            output = self.convert(name, read(os.path.join(RESOURCES, name)))
            self.assertEqual(output, read(os.path.join(RESOURCES, 'output', name)))

    def test_multiple_texts(self):
        """Each text of a file is converted separately"""

        texts = [read(os.path.join(RESOURCES, name)) for name in TEXTS]
        expected = ''.join(self.convert(name, text) for name, text in zip(TEXTS, texts))

        output = self.convert('texts.conll', '\n'.join(texts))

        self.assertEqual(output, expected)

        lines = output.splitlines()
        self.assertEqual([line for line in lines if line.startswith('#new_text=')],
                         ['#new_text=P100065', '#new_text=P100149', '#new_text=P115087'])
        # The IDs and heads start again in each text
        self.assertEqual([line.split('\t')[0] for line in lines if line.startswith('1\t')], ['1', '1', '1'])

    def test_new_text_with_spaces(self):
        """Texts can also start with '# new_text = ', followed by other comments"""

        content = (
            '# new_text = P1\n'
            '#automated annotation: morph\n'
            '# ID\tFORM\tSEGM\tXPOSTAG\tHEAD\tDEPREL\tMISC\n'
            'o.1.1\tlugal\tlugal[king]\tN\t_\t_\t_\n'
            '# new_text = P2\n'
            '# ID\tFORM\tSEGM\tXPOSTAG\tHEAD\tDEPREL\tMISC\n'
            'o.1.1\tdumu\tdumu[child]\tN\t_\t_\t_\n'
            'o.1.2\tlugal\tlugal[king]\tN\to.1.1\t_\t_\n'
        )

        output = self.convert('texts.conll', content)

        header = '#ID\tFORM\tLEMMA\tUPOSTAG\tXPOSTAG\tFEATS\tHEAD\tDEPREL\tDEPS\tMISC'
        self.assertEqual(output.splitlines(), [
            '# new_text = P1',
            header,
            '1\tlugal\tlugal[king]\tNOUN\tN\tNumber=Sing\t_\t_\t_\t_',
            '',
            '# new_text = P2',
            header,
            '1\tdumu\tdumu[child]\tNOUN\tN\tNumber=Sing\t_\t_\t_\t_',
            '2\tlugal\tlugal[king]\tNOUN\tN\tNumber=Sing\t1\t_\t_\t_',
            '',
        ])


if __name__ == '__main__':
    unittest.main()
