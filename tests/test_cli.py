import os
import shutil
import tempfile
import unittest

from click.testing import CliRunner

from cdliconll2conllu.cli import main

RESOURCES = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, 'resources')


def read_lines(path):
    with open(path, encoding='utf-8') as f:
        return f.read().splitlines()


def write_lines(path, lines):
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')


class TestCli(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.input_folder = os.path.join(self.tmp, 'input')
        os.makedirs(self.input_folder)
        for name in ('P100065.conll', 'P115087.conll'):
            shutil.copy(os.path.join(RESOURCES, name), self.input_folder)
        self.input_file = os.path.join(self.input_folder, 'P100065.conll')
        self.runner = CliRunner()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def add_syntax(self, conllu_file, syntax_file):
        """Annotate a CoNLL-U file as a parser would: each word depends on the previous one"""

        lines = []
        for line in read_lines(conllu_file):
            if line and not line.startswith('#'):
                fields = line.split('\t')
                fields[6] = str(int(fields[0]) - 1)
                fields[7] = 'root' if fields[0] == '1' else 'dep'
                line = '\t'.join(fields)
            lines.append(line)
        write_lines(syntax_file, lines)

    def test_convert_file(self):
        """Converting a CDLI-CoNLL file doesn't ask for a CoNLL-U file"""

        result = self.runner.invoke(main, ['-i', self.input_file])

        self.assertEqual(result.exit_code, 0, result.output)
        self.assertNotIn('Input path with sytnax', result.output)

        output = read_lines(os.path.join(self.input_folder, 'output_2', 'P100065.conll'))
        self.assertEqual(output[0], '#new_text=P100065')
        self.assertEqual(output[1], '#ID\tFORM\tLEMMA\tUPOSTAG\tXPOSTAG\tFEATS\tHEAD\tDEPREL\tDEPS\tMISC')
        self.assertEqual(output[2].split('\t')[:5], ['1', '1(u)', '1(u)[ten]', 'NUM', 'NU'])
        self.assertFalse(os.path.exists(os.path.join(self.input_folder, 'output_me')))

    def test_convert_folder(self):
        """Every CDLI-CoNLL file of a folder is converted"""

        output_folder = os.path.join(self.tmp, 'new', 'conllu')

        result = self.runner.invoke(main, ['-i', self.input_folder, '-o', output_folder])

        self.assertEqual(result.exit_code, 0, result.output)
        self.assertEqual(sorted(os.listdir(output_folder)), ['P100065.conll', 'P115087.conll'])

    def test_merge_syntax(self):
        """The syntax of a CoNLL-U file is merged into the CDLI-CoNLL file"""

        result = self.runner.invoke(main, ['-i', self.input_file, '-o', self.tmp])
        self.assertEqual(result.exit_code, 0, result.output)

        syntax_file = os.path.join(self.tmp, 'P100065.conllu')
        self.add_syntax(os.path.join(self.tmp, 'P100065.conll'), syntax_file)
        merged_folder = os.path.join(self.tmp, 'merged')

        result = self.runner.invoke(main, ['-i', self.input_file, '-s', syntax_file, '-o', merged_folder])

        self.assertEqual(result.exit_code, 0, result.output)
        self.assertEqual(os.listdir(merged_folder), ['P100065_new.conll'])

        merged = read_lines(os.path.join(merged_folder, 'P100065_new.conll'))
        self.assertEqual(merged[0], '#new_text=P100065')
        self.assertEqual(merged[1], '#ID\tFORM\tSEGM\tXPOSTAG\tHEAD\tDEPREL\tMISC')
        # The heads point to the original IDs of the words
        self.assertEqual(merged[2].split('\t')[:6], ['o.1.1', '1(u)', '1(u)[ten]', 'NU', '0', 'root'])
        self.assertEqual(merged[3].split('\t')[:6], ['o.1.2', 'gin2', 'gig[unit]', 'N', 'o.1.1', 'dep'])

    def test_merge_syntax_folder(self):
        """The CoNLL-U files of a folder are matched by name"""

        syntax_folder = os.path.join(self.tmp, 'syntax')
        result = self.runner.invoke(main, ['-i', self.input_folder, '-o', syntax_folder])
        self.assertEqual(result.exit_code, 0, result.output)
        os.remove(os.path.join(syntax_folder, 'P100065.conll'))

        merged_folder = os.path.join(self.tmp, 'merged')
        result = self.runner.invoke(main, ['-i', self.input_folder, '-s', syntax_folder, '-o', merged_folder])

        self.assertEqual(result.exit_code, 0, result.output)
        self.assertIn('Skipping', result.output)
        self.assertEqual(os.listdir(merged_folder), ['P115087_new.conll'])

    def test_merge_syntax_folder_with_file(self):
        """A folder can't be merged with a single CoNLL-U file"""

        result = self.runner.invoke(main, ['-i', self.input_folder, '-s', self.input_file])

        self.assertEqual(result.exit_code, 2)
        self.assertIn('must be a folder', result.output)


if __name__ == '__main__':
    unittest.main()
