#!/usr/bin/env python3
"""Check tracked-file targets, project coverage, generated indexes and source syntax."""
import ast
from collections import Counter
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote, urlsplit
import yaml
from repository_index import ROOT, generated, projects, tracked_files


def main():
    files=tracked_files(); errors=[]; counts=Counter()
    def require(condition, message):
        if not condition:errors.append(message)
    catalogue=projects()
    expected={item['path'] for item in catalogue}
    actual={p.name for p in ROOT.iterdir() if p.is_dir() and (p.name in expected or p.name.startswith('Project'))}
    require(actual==expected, 'Project directory/catalogue mismatch: '+repr(actual.symmetric_difference(expected)))
    require(len({item['id'] for item in catalogue}) == len(catalogue), 'Topic IDs must be unique')
    for item in catalogue:
        require(item['path'] == item['id'] and re.fullmatch(r'[a-z][a-z0-9-]*', item['path']), 'Topic ID/path mismatch: '+item['path'])
        for field in ('start','lab','reference','exercises'):
            if item.get(field):require((ROOT/item['path']/item[field]).is_file(), 'Missing catalogue '+field+': '+item['path']+'/'+item[field])
        if item.get('workflow'):require((ROOT/item['workflow']).is_file(), 'Missing workflow: '+item['workflow'])
    try:
        for name,text in generated().items():
            require((ROOT/name).is_file() and (ROOT/name).read_text()==text, 'Stale generated index: '+name)
    except ValueError as error:
        errors.append('Invalid catalogue/navigation: '+str(error))
    def check_target(source, target):
        target=target.strip().strip('<>')
        parsed=urlsplit(target)
        if parsed.scheme or parsed.netloc:
            prefix='https://github.com/iulucan/devops-zoo/'
            if target.startswith(prefix+'blob/main/') or target.startswith(prefix+'tree/main/'):
                path=unquote(parsed.path.split('/main/',1)[1])
                require((ROOT/path).exists(), f'{source}: missing own-repo main target {target}')
                counts['own_repo_main_links']+=1
            return
        if not parsed.path:return
        path=(ROOT/source).parent/unquote(parsed.path)
        require(path.exists(), f'{source}: missing file target {target}')
        counts['relative_file_links']+=1
    for name in files:
        path=ROOT/name;blob=path.read_bytes()
        try:text=blob.decode('utf8')
        except UnicodeDecodeError:
            counts['binary_assets']+=1;continue
        counts['text_files']+=1
        if path.suffix=='.md':
            # Links inside fenced teaching snippets are not rendered hyperlinks.
            rendered=re.sub(r'^```[^\n]*\n.*?^```\s*$', '', text, flags=re.M|re.S)
            for target in re.findall(r'\]\(([^()\n]+)\)',rendered):
                check_target(name,target)
            for target in re.findall(r'<(?:img|a)\b[^>]*\b(?:src|href)="([^"]+)"', rendered):
                check_target(name,target)
            counts['markdown_files']+=1
        try:
            if path.suffix=='.py':ast.parse(text);counts['python_files']+=1
            elif path.suffix=='.json':json.loads(text);counts['json_files']+=1
            elif path.suffix in ('.yml','.yaml'):
                if 'templates' in path.parts and ('hello-chart' in path.parts or 'bootstrap-chart' in path.parts):
                    counts['helm_templates_for_rendering']+=1
                else:
                    list(yaml.load_all(text,Loader=yaml.CSafeLoader));counts['plain_yaml_files']+=1
            elif path.suffix=='.sh':
                result=subprocess.run(['bash','-n',str(path)],text=True,capture_output=True)
                require(result.returncode==0, f'{name}: shell syntax: {result.stderr.strip()}')
                counts['shell_files']+=1
        except (SyntaxError,ValueError,yaml.YAMLError) as error:
            errors.append(f'{name}: syntax: {error}')
    if errors:
        for error in errors:print('FAIL '+error)
        raise SystemExit(1)
    print('PASS repository structure, catalogue, file targets and syntax')
    print(json.dumps(dict(tracked_files=len(files),projects=len(catalogue),**counts),sort_keys=True))


if __name__=='__main__':main()
