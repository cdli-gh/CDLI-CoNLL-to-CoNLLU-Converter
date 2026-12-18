import os
import click
from stat import ST_MODE, S_ISREG

from cdliconll2conllu.converter import CdliCoNLLtoCoNLLUConverter
from cdliconll2conllu.conllu_to_cdli_conll import CoNLLU_to_Cdli_CoNLL


def file_process(cdliconllInFile, output_folder, verbose=False):
    convertor = CdliCoNLLtoCoNLLUConverter(cdliconllInFile, output_folder, verbose)
    convertor.convert()
    convertor.writeToFile()

def to_cdli_conllu(cdliconllInFile, conlluSyntaxFile, output_folder=None):
    convertor_2 = CoNLLU_to_Cdli_CoNLL(cdliconllInFile, conlluSyntaxFile, output_folder)
    convertor_2.write_new_file()


def check_and_process(pathname, output_folder, input_path_with_syntax=None, verbose=False):
    mode = os.stat(pathname)[ST_MODE]

    if S_ISREG(mode) and pathname.lower().endswith('.conll'):
        # It's a file, call the callback function
        if verbose:
            click.echo('\nInfo: Processing {0}.'.format(pathname))

        if input_path_with_syntax is None:
            file_process(pathname, output_folder, verbose)
        elif os.path.isfile(input_path_with_syntax):
            to_cdli_conllu(pathname, input_path_with_syntax, output_folder)
        else:
            click.echo("\nWarning: Skipping {0}, the CoNLL-U file {1} doesn't exist.".format(
                pathname, input_path_with_syntax))


@click.command()
@click.option('--input_path', '-i', type=click.Path(exists=True, writable=True), prompt=True, required=True,
              help='Input the CDLI-CoNLL file/folder name.')
@click.option('--input_path_with_sytnax', '-s', type=click.Path(exists=True, writable=True), default=None, required=False,
              help='Input the CoNLL-U file/folder name with the syntax annotations. When it is given, '
                   'the annotations are merged into the CDLI-CoNLL input, instead of converting it to '
                   'CoNLL-U. With an input folder, the CoNLL-U files must have the same names as the '
                   'CDLI-CoNLL ones.')
@click.option('--verbose', '-v', default=False, required=False, is_flag=True, help='Enables verbose mode')
@click.option('--output_folder', '-o', default=None, type=click.Path(), required=False, help='Used to specify the output folder.')
@click.version_option()
def main(input_path, output_folder, verbose, input_path_with_sytnax):
    syntax_path = input_path_with_sytnax

    if os.path.isdir(input_path):
        if syntax_path is not None and not os.path.isdir(syntax_path):
            raise click.BadParameter('must be a folder when the input path is a folder.',
                                     param_hint="'--input_path_with_sytnax' / '-s'")

        with click.progressbar(sorted(os.listdir(input_path)), label='Info: Converting the files') as bar:
            for f in bar:
                pathname = os.path.join(input_path, f)
                syntax_file = None if syntax_path is None else os.path.join(syntax_path, f)

                check_and_process(pathname, output_folder, syntax_file, verbose)
    else:
        if syntax_path is not None and os.path.isdir(syntax_path):
            syntax_path = os.path.join(syntax_path, os.path.basename(input_path))

        check_and_process(input_path, output_folder, syntax_path, verbose)

if __name__=='__main__':
    main()
