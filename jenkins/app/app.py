"""Small dependency-free application packaged by the Jenkins learning pipeline."""
import json
import os


def normalize_environment(value):
    environment = value.strip().lower()
    if environment not in {"dev", "staging", "prod"}:
        raise ValueError("environment must be dev, staging, or prod")
    return environment


def build_metadata(environment):
    return {"environment": normalize_environment(environment), "service": "jenkins-demo", "schema_version": 1}


def main():
    print(json.dumps(build_metadata(os.environ.get("LAB_ENV", "dev")), sort_keys=True))


if __name__ == "__main__":
    main()
