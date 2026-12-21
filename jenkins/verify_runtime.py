#!/usr/bin/env python3
"""Verify this lab through authenticated Jenkins APIs; never print credentials."""
import argparse
import base64
import hashlib
from http.cookiejar import CookieJar
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPCookieProcessor, ProxyHandler, Request, build_opener
import zipfile


def require(condition, message):
    if not condition:
        raise ValueError(message)


def wait_for(check, timeout, label):
    deadline = time.monotonic() + timeout
    last = 'not ready'
    while time.monotonic() < deadline:
        try:
            value = check()
            if value:
                return value
        except (OSError, ValueError, KeyError) as error:
            last = str(error)
        time.sleep(2)
    raise ValueError(f'Timed out waiting for {label}: {last}')


class Jenkins:
    def __init__(self, url, password):
        self.url = url.rstrip('/') + '/'
        self.auth = 'Basic ' + base64.b64encode(f'iulucan:{password}'.encode()).decode()
        self.opener = build_opener(ProxyHandler({}), HTTPCookieProcessor(CookieJar()))
        self.crumb = {}

    def request(self, path, data=None, content_type=None):
        headers = {'Authorization': self.auth}
        if data is not None:
            headers.update(self.crumb)
            headers['Content-Type'] = content_type or 'application/x-www-form-urlencoded'
        with self.opener.open(Request(self.url + path, data=data, headers=headers), timeout=15) as response:
            return response.read(), response.headers

    def json(self, path, **query):
        if query:
            path += '?' + urlencode(query)
        return json.loads(self.request(path)[0])

    def initialize_crumb(self):
        result = self.json('crumbIssuer/api/json')
        self.crumb = {result['crumbRequestField']: result['crumb']}

    def validate_pipeline(self, source):
        boundary = 'jenkins-learning-boundary'
        body = (f'--{boundary}\r\nContent-Disposition: form-data; name="jenkinsfile"\r\n\r\n'
                + source + f'\r\n--{boundary}--\r\n').encode()
        return self.request('pipeline-model-converter/validate', body,
                            f'multipart/form-data; boundary={boundary}')[0].decode()

    def build(self, inject):
        body = urlencode({'INJECT_FAILURE': str(inject).lower()}).encode()
        _, headers = self.request('job/lab-pipeline/buildWithParameters', body)
        location = urlsplit(headers['Location']).path.strip('/')
        require(location.startswith('queue/item/'), 'unexpected build queue location')
        queued = wait_for(lambda: self.json(location + '/api/json').get('executable'), 180, 'queued build')
        number = queued['number']
        path = f'job/lab-pipeline/{number}/'
        result = wait_for(lambda: self.finished(path), 240, f'build {number}')
        return path, result

    def finished(self, path):
        result = self.json(path + 'api/json', tree='number,result,building,artifacts[relativePath]')
        return result if not result['building'] and result['result'] else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', default='http://127.0.0.1:18080')
    parser.add_argument('--output', type=Path, default=Path('.lab-output/jenkins'))
    args = parser.parse_args()
    password = os.environ.get('JENKINS_ADMIN_PASSWORD')
    require(password, 'JENKINS_ADMIN_PASSWORD is required')
    root = Path(__file__).resolve().parent
    client = Jenkins(args.url, password)
    args.output.mkdir(parents=True, exist_ok=True)

    def agent_ready():
        data = client.json('computer/api/json', tree='computer[displayName,offline,numExecutors]')
        return data if any(c['displayName'] == 'lab-agent' and not c['offline'] for c in data['computer']) else None

    computers = wait_for(agent_ready, 300, 'authenticated Jenkins and online agent')['computer']
    agents = [c for c in computers if c['displayName'] == 'lab-agent']
    controllers = [c for c in computers if c['displayName'] != 'lab-agent']
    require(len(agents) == len(controllers) == 1, 'expected one controller and one agent')
    require(controllers[0]['numExecutors'] == 0 and agents[0]['numExecutors'] == 1, 'incorrect executor isolation')
    print('PASS: controller has zero executors; separate agent is online')
    _, headers = client.request('api/json')
    core_version = headers['X-Jenkins']
    require(core_version == '2.580.2', 'unexpected Jenkins core version')

    try:
        with build_opener(ProxyHandler({})).open(client.url + 'api/json', timeout=10):
            raise ValueError('anonymous API read was unexpectedly allowed')
    except HTTPError as error:
        require(error.code in (401, 403), 'unexpected anonymous API status')
    print('PASS: anonymous API reads denied')

    inventory = client.json('pluginManager/api/json', tree='plugins[shortName,version,active]')['plugins']
    installed = {p['shortName']: p for p in inventory}
    for line in (root / 'plugins.txt').read_text().splitlines():
        if line and not line.startswith('#'):
            name, plugin_version = line.split(':', 1)
            require(name in installed and installed[name]['active'] and installed[name]['version'] == plugin_version,
                    f'plugin mismatch: {name}')
    (args.output / 'plugins.json').write_text(json.dumps(inventory, indent=2) + '\n')
    client.initialize_crumb()
    validation = client.validate_pipeline((root / 'Jenkinsfile').read_text())
    require('Jenkinsfile successfully validated' in validation, 'Declarative Jenkinsfile validation failed: ' + validation)
    print('PASS: Declarative Jenkinsfile validated by Jenkins')

    outcomes = []
    for phase, inject in [('healthy', False), ('failure', True), ('recovered', False)]:
        path, build = client.build(inject)
        number = build['number']
        expected = 'FAILURE' if inject else 'SUCCESS'
        require(build['result'] == expected, f'build {number} expected {expected}, got {build["result"]}')
        tests = client.json(path + 'testReport/api/json')
        failures = tests['failCount']
        require(tests['passCount'] + failures + tests['skipCount'] == 3, 'unexpected JUnit test count')
        require(failures == int(inject) and tests['skipCount'] == 0, 'unexpected JUnit failure count')
        console = client.request(path + 'consoleText')[0].decode()
        (args.output / f'build-{number}-console.log').write_text(console)
        artifacts = {a['relativePath'] for a in build['artifacts']}
        result = {'phase': phase, 'number': number, 'result': build['result'], 'tests': 3,
                  'failures': failures, 'artifacts': sorted(artifacts)}
        if inject:
            require(not artifacts, 'failed build unexpectedly archived a package')
            require('intentionally-wrong' in console and 'test_metadata_contract' in console,
                    'failure was not the intended assertion')
            require('Stage "Package" skipped' in console and 'PACKAGE_STAGE_EXECUTED' not in console,
                    'package stage was not skipped after test failure')
        else:
            expected_files = {'dist/demo.pyz', 'dist/environment.json', 'dist/SHA256SUMS', 'dist/source-revision.txt'}
            require(artifacts == expected_files, 'unexpected successful-build artifact set')
            output = args.output / f'build-{number}'
            output.mkdir(exist_ok=True)
            downloaded = {}
            for relative in sorted(artifacts):
                data = client.request(path + 'artifact/' + relative)[0]
                downloaded[relative] = data
                (output / Path(relative).name).write_bytes(data)
            digest = hashlib.sha256(downloaded['dist/demo.pyz']).hexdigest()
            require(downloaded['dist/SHA256SUMS'].decode().split() == [digest, 'dist/demo.pyz'], 'artifact checksum mismatch')
            with zipfile.ZipFile(io.BytesIO(downloaded['dist/demo.pyz'])) as archive:
                require(set(archive.namelist()) == {'app.py', '__main__.py'}, 'unexpected zipapp contents')
                require(archive.read('app.py') == (root / 'app/app.py').read_bytes(), 'packaged source differs')
            run = subprocess.run([sys.executable, str(output / 'demo.pyz')], capture_output=True, text=True,
                                 timeout=10, env={'LAB_ENV': 'dev'})
            metadata = {'environment': 'dev', 'service': 'jenkins-demo', 'schema_version': 1}
            require(run.returncode == 0 and json.loads(run.stdout) == metadata, 'downloaded zipapp did not execute correctly')
            require(json.loads(downloaded['dist/environment.json']) == metadata, 'packaged metadata differs')
            require(downloaded['dist/source-revision.txt'].decode().strip() == os.environ['LAB_SOURCE_REVISION'], 'source revision differs')
            result['sha256'] = digest
        outcomes.append(result)
        print(f'PASS: {phase} build {number}: {expected}, JUnit counts and artifacts verified')

    summary = {'jenkins_version': core_version, 'controller_executors': 0, 'agent_executors': 1,
               'anonymous_api_denied': True, 'jenkinsfile_validated': True, 'builds': outcomes}
    (args.output / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print('PASS: Jenkins success, intended failure, skipped packaging, recovery, and downloaded artifacts')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.SubprocessError, zipfile.BadZipFile) as error:
        print(f'FAIL: {error}', file=sys.stderr)
        sys.exit(1)
