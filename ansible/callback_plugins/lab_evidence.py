"""Collect task outcomes without recording variables, results or module arguments."""
import json
import os
from pathlib import Path

from ansible.plugins.callback import CallbackBase


class CallbackModule(CallbackBase):
    CALLBACK_VERSION = 2.0
    CALLBACK_TYPE = 'aggregate'
    CALLBACK_NAME = 'lab_evidence'
    CALLBACK_NEEDS_ENABLED = True

    def __init__(self):
        super().__init__()
        self.events = []
        self.handlers = set()

    def v2_playbook_on_handler_task_start(self, task):
        self.handlers.add(str(task._uuid))

    def _record(self, result, failed=False):
        event = {
            'host': result._host.get_name(),
            'task': result._task.get_name(),
            'action': result._task.action,
            'changed': bool(result._result.get('changed', False)),
            'handler': str(result._task._uuid) in self.handlers,
            'failed': failed,
        }
        # Only stable guard identifiers, never arbitrary exception/result text.
        if failed and not result._result.get('_ansible_no_log', False):
            message = str(result._result.get('msg', ''))
            for identifier in ('LAB_INPUT_VALIDATION', 'LAB_OWNERSHIP_VALIDATION'):
                if message.startswith(identifier):
                    event['guard'] = identifier
        self.events.append(event)

    def v2_runner_on_ok(self, result):
        self._record(result)

    def v2_runner_on_failed(self, result, ignore_errors=False):
        self._record(result, failed=True)

    def v2_playbook_on_stats(self, stats):
        destination = os.environ.get('ANSIBLE_LAB_REPORT')
        if destination:
            path = Path(destination)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps({
                'hosts': {host: stats.summarize(host) for host in stats.processed},
                'events': self.events,
            }, indent=2) + '\n')
