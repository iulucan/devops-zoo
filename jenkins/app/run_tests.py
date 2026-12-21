"""Run unittest and emit JUnit XML without adding Python dependencies."""
import argparse
from pathlib import Path
import sys
import time
import unittest
import xml.etree.ElementTree as ET


class XMLResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.records = []

    def startTest(self, test):
        super().startTest(test)
        self.started = time.monotonic()
        classname, name = test.id().rsplit(".", 1)
        self.current = ET.Element("testcase", classname=classname, name=name)

    def addFailure(self, test, err):
        super().addFailure(test, err)
        ET.SubElement(self.current, "failure", message=str(err[1])).text = self._exc_info_to_string(err, test)

    def addError(self, test, err):
        super().addError(test, err)
        ET.SubElement(self.current, "error", message=str(err[1])).text = self._exc_info_to_string(err, test)

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        ET.SubElement(self.current, "skipped", message=reason)

    def stopTest(self, test):
        self.current.set("time", f"{time.monotonic() - self.started:.6f}")
        self.records.append(self.current)
        super().stopTest(test)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, default=Path("reports/tests.xml"))
    args = parser.parse_args()
    suite = unittest.defaultTestLoader.discover(".", pattern="test_app.py")
    result = unittest.TextTestRunner(stream=sys.stdout, verbosity=2, resultclass=XMLResult).run(suite)
    report = ET.Element("testsuite", name="jenkins-demo", tests=str(result.testsRun),
                        failures=str(len(result.failures)), errors=str(len(result.errors)),
                        skipped=str(len(result.skipped)))
    report.extend(result.records)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(report).write(args.report, encoding="utf-8", xml_declaration=True)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
