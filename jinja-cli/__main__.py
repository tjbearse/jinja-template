import argparse
import functools
import pathlib
from sys import stdout
from jinja2 import Environment, FileSystemLoader, select_autoescape
import csv
import tomllib
import json

repo_root = pathlib.Path(__file__).resolve().parent.parent
template_dir = repo_root / 'templates'

def load_csv(fp):
    with open(fp, 'r') as f:
        return list(csv.DictReader(f))

def load_toml(fp):
    with open(fp, 'rb') as f:
        return tomllib.load(f)

def load_json(fp):
     with open(fp, 'r') as f:
          return json.load(f)

def wrap_in_dict(func, kw='data'):
    """
    csv and json don't give top level names.
    decorate with wrap_in_dict to ensure a named variable
    """
    @functools.wraps(func)
    def inner(*args,**kwargs):
        data = func(*args, **kwargs)
        return {kw: data}
    return inner

def root_relative_paths(func):
    @functools.wraps(func)
    def inner(fp, *args,**kwargs):
        fp = repo_root / fp
        return func(fp, *args, **kwargs) 
    return inner

class MyArgs(argparse.Namespace):
    data: dict
    template: pathlib.Path
    output: argparse.FileType
    debug: bool


def parse_args():
    parser = argparse.ArgumentParser('jinja-cli', description="Renders a template with optional data loading.")
    parser.add_argument('template', type=pathlib.Path, help="jinja template file")
    parser.add_argument('output', type=argparse.FileType('w'), nargs='?', default=stdout)
    data = parser.add_argument_group('data sources')
    data.add_argument('--toml', metavar="FILE", dest='data', type=load_toml)
    data.add_argument('--csv',  metavar="FILE", dest='data', type=wrap_in_dict(load_csv))
    data.add_argument('--json', metavar="FILE", dest='data', type=wrap_in_dict(load_json))

    parser.add_argument('--debug', action='store_true')
    return parser.parse_args(namespace=MyArgs())


def main(args: MyArgs):
    extensions = []
    if args.debug:
        extensions.append('jinja2.ext.debug')

    env = Environment(
        loader=FileSystemLoader(template_dir),
        autoescape=select_autoescape(),
        extensions=extensions
    )
    env.globals.update(
        load_toml=root_relative_paths(load_toml),
        load_json=root_relative_paths(load_json),
        load_csv=root_relative_paths(load_csv),
    )

    relative = args.template.resolve().relative_to(template_dir)
    template = env.get_template(str(relative))
    template.stream(args.data or dict()).dump(args.output)
if __name__ == '__main__':
	main(parse_args())